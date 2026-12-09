"""ES-0014 · Piezas comunes de los tres conceptos volumétricos del colibrí.

Todo se construye con puntos de control leídos de las mediciones del isotipo
(medir_isotipo.py -> mediciones.json), en píxeles de la imagen de 1024 px.
No se calca ni se importa el isotipo: es solo referencia de comparación.

Unidades: 1 unidad = 100 px del isotipo. Origen en el centro de la imagen.
Ejes: +X hacia el pico, +Z arriba, Y profundidad (el isotipo no la define).
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Vector

ESC = 100.0
SALIDA = "/work/salida"


def P(px, py):
    return ((px - 512.0) / ESC, (512.0 - py) / ESC)


def Ps(lista):
    return np.array([P(x, y) for x, y in lista], dtype=float)


# ----------------------------------------------------------------------------
# Datos medidos (px del isotipo).
# Cabeza: eje horizontal de la punta del pico a la punta de la nuca. (x, y, radio)
CABEZA = [
    (992, 415, 1), (960, 412, 5.5), (920, 410, 8), (880, 411.5, 9.5), (840, 415.5, 11.5),
    (820, 416, 17), (800, 417.5, 23.5), (780, 419, 32), (760, 422, 43), (740, 422, 54),
    (720, 419, 58), (700, 419, 62), (680, 421, 64), (660, 422, 62), (640, 423, 56),
    (620, 425, 47), (600, 427, 35), (580, 430, 22), (560, 431, 10), (540, 432, 2),
]
# Cuerpo y tentáculo: una sola curva, del cuello a la punta del gancho.
# (x, y, semigrosor de perfil, semigrosor en profundidad o None = 0,92 del de perfil)
EJE = [
    (684, 395, 30, 40), (682, 430, 62, 64), (677, 460, 95, 67), (678, 480, 79, 65),
    (677, 500, 68, 62), (673, 540, 57, 53), (660, 582, 56, 52),
    (634, 620, 56, None), (593, 660, 58, None), (545, 700, 62, None), (495, 740, 62, None),
    (450, 780, 60, None), (420, 812, 56, None), (403, 850, 53, None), (397, 890, 48, None),
    (398, 925, 45, None), (412, 958, 40, None), (445, 983, 26, None), (480, 988, 21, None),
    (505, 990, 14, None), (525, 987, 9, None), (540, 981, 5, None), (550, 978, 1, None),
]
INICIO_TENTACULO_PY = 640  # por debajo de esta fila el cuerpo ya es tentáculo
PIVOTE_CABEZA = (700, 425)

# Plumas del ala: borde superior e inferior, de la punta a la raíz.
ALA = [
    {  # pluma 1 (la más larga)
        "sup": [(36, 15), (46, 40), (66, 80), (91, 120), (121, 160), (157, 200), (199, 240),
                (246, 280), (303, 320), (370, 360), (445, 400), (518, 440), (575, 480)],
        "inf": [(36, 15), (31, 50), (32, 100), (41, 140), (57, 180), (82, 220), (117, 260),
                (164, 300), (223, 340), (291, 380), (359, 420), (419, 460), (500, 505), (590, 530)],
    },
    {  # pluma 2
        "sup": [(51, 220), (60, 230), (80, 254), (100, 275), (140, 310), (180, 337), (220, 359),
                (260, 380), (300, 400), (340, 420), (380, 441), (417, 460), (500, 500), (590, 520)],
        "inf": [(51, 220), (60, 246), (80, 289), (100, 322), (120, 347), (140, 367), (160, 384),
                (200, 409), (240, 430), (280, 447), (320, 462), (360, 478), (400, 494), (440, 515),
                (500, 545), (595, 555)],
    },
    {  # pluma 3 (la corta)
        "sup": [(212, 440), (240, 450), (280, 463), (320, 476), (360, 489), (400, 502), (440, 520),
                (500, 540), (595, 545)],
        "inf": [(212, 440), (240, 462), (260, 476), (300, 502), (340, 523), (380, 541), (420, 556),
                (434, 568), (500, 578), (588, 574)],
    },
]
# Prolongación de la raíz dentro del cuerpo (solo en conceptos que funden ala y cuerpo).
RAIZ_FUNDIDA = [{"sup": (640, 482), "inf": (640, 518)}, {"sup": (640, 510), "inf": (640, 550)},
                {"sup": (640, 540), "inf": (640, 582)}]

# Plumas de la cola: borde izquierdo (exterior) y derecho (hacia la banda), punta -> raíz.
COLA = [
    {
        "sup": [(98, 984), (125, 960), (165, 920), (190, 880), (206, 840), (217, 800), (227, 760),
                (243, 720), (267, 680), (306, 640), (372, 600), (434, 572), (510, 560)],
        "inf": [(98, 984), (140, 980), (181, 960), (202, 940), (228, 900), (248, 860), (267, 820),
                (290, 780), (310, 745), (380, 690), (470, 630), (560, 585)],
    },
    {
        "sup": [(200, 972), (221, 940), (245, 900), (262, 860), (278, 820), (298, 780), (310, 745),
                (360, 690), (440, 630), (540, 575)],
        "inf": [(200, 972), (227, 960), (253, 940), (288, 900), (308, 860), (328, 820), (345, 780),
                (372, 740), (414, 700), (474, 660), (539, 620), (582, 580)],
    },
]

# Ventosas: centro y diámetro exterior (px). Siete anillos y un punto.
VENTOSAS = [(661, 660, 12), (618, 702, 26), (566, 739, 30), (509, 771, 32), (459, 809, 33),
            (429, 860, 30), (428, 914, 28), (459, 960, 25)]

# El ala gira alrededor del eje del tronco (casi vertical en la postura del isotipo): así su
# plano no queda de canto en la vista frontal y el aleteo es un barrido horizontal.
BISAGRA_ALA = {"h": P(660, 560), "d": (-0.333, -0.943), "e": (-0.943, 0.333)}
_d = np.array(P(227, 960)) - np.array(P(582, 580))
_d = _d / np.linalg.norm(_d)
BISAGRA_COLA = {"h": P(582, 580), "d": tuple(_d), "e": (_d[1], -_d[0])}


# ----------------------------------------------------------------------------
# Geometría
def remuestrear(pts, n, suavizado=2):
    """Remuestreo lineal por longitud de arco (de las dos primeras columnas) y suavizado."""
    pts = np.asarray(pts, dtype=float)
    seg = np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1)
    s = np.concatenate(([0.0], np.cumsum(seg)))
    t = np.linspace(0.0, s[-1], n)
    out = np.stack([np.interp(t, s, pts[:, k]) for k in range(pts.shape[1])], axis=1)
    for _ in range(suavizado):
        out[1:-1] = 0.25 * out[:-2] + 0.5 * out[1:-1] + 0.25 * out[2:]
    return out


def eje_cabeza(n=70):
    """Devuelve (C[n,3], r[n]) del eje pico-cabeza-nuca."""
    m = remuestrear(np.array([[*P(x, y), r / ESC] for x, y, r in CABEZA]), n, 2)
    C = np.zeros((n, 3))
    C[:, 0] = m[:, 0]
    C[:, 2] = m[:, 1]
    return C, m[:, 2]


def girar_cabeza(objs, grados):
    """Guiñada de la cabeza alrededor de un eje vertical por el cuello."""
    from mathutils import Matrix
    px, _ = P(*PIVOTE_CABEZA)
    M = Matrix.Translation((px, 0, 0)) @ Matrix.Rotation(math.radians(grados), 4, "Z") @ \
        Matrix.Translation((-px, 0, 0))
    for ob in objs:
        ob.matrix_world = M @ ob.matrix_world


def eje_cuerpo(n=130, pose=None):
    """Devuelve (C[n,3], r_perfil[n], r_fondo[n], indice_inicio_tentaculo)."""
    pose = pose or {}
    datos = np.array([[*P(x, y), r / ESC, (rb if rb is not None else 0.92 * r) / ESC]
                      for x, y, r, rb in EJE])
    m = remuestrear(datos, n, 3)
    C = np.zeros((n, 3))
    C[:, 0] = m[:, 0]
    C[:, 2] = m[:, 1]
    r, rb = m[:, 2], m[:, 3]
    z_t = P(0, INICIO_TENTACULO_PY)[1]
    i_t = int(np.argmax(C[:, 2] < z_t))
    # --- pose: rizo del tentáculo (giro acumulado en el plano del perfil) y vaivén lateral
    rizo = math.radians(pose.get("rizo", 0.0))
    vaiven = pose.get("vaiven", 0.0)
    if rizo or vaiven:
        seg = np.diff(C[i_t:], axis=0)
        k = len(seg)
        nuevo = [C[i_t].copy()]
        for j, v in enumerate(seg):
            a = rizo * ((j + 1) / k) ** 1.5
            ca, sa = math.cos(a), math.sin(a)
            w = np.array([v[0] * ca + v[2] * sa, 0.0, -v[0] * sa + v[2] * ca])
            nuevo.append(nuevo[-1] + w)
        C[i_t:] = np.array(nuevo)
        f = np.linspace(0.0, 1.0, k + 1)
        C[i_t:, 1] += vaiven * np.sin(f * math.pi * 0.75) * f
    return C, r, rb, i_t


def marcos(C):
    """Tangente, normal (ventral, en el plano del perfil), binormal (~Y) y compensación de radio."""
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    T0 = T.copy()
    n = len(C)
    if n > 20:
        # Tangentes suavizadas: las secciones giran más despacio que el eje y no se cruzan
        # en las curvas cerradas (garganta y gancho), donde el radio supera al de curvatura.
        sigma = n / 20.0
        k = np.arange(-int(3 * sigma), int(3 * sigma) + 1)
        g = np.exp(-0.5 * (k / sigma) ** 2)
        g /= g.sum()
        Tp = np.pad(T, ((len(k) // 2, len(k) // 2), (0, 0)), mode="edge")
        T = np.stack([np.convolve(Tp[:, c], g, mode="valid") for c in range(3)], axis=1)
        T /= np.linalg.norm(T, axis=1)[:, None]
    Y = np.array([0.0, 1.0, 0.0])
    B = Y[None, :] - (T @ Y)[:, None] * T
    B /= np.linalg.norm(B, axis=1)[:, None]
    N = np.cross(T, B)
    # Compensación: una sección inclinada respecto al eje real se ve más estrecha de perfil.
    comp = 1.0 / np.clip(np.einsum("ij,ij->i", T, T0), 0.6, 1.0)
    return T, N, B, comp


def _objeto(nombre, verts, caras, suave):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(v) for v in verts], [], caras)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [suave] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material_gris())
    return ob


def barrido(nombre, C, rn, rb, lados=24, suave=True):
    """Tubo de sección elíptica (rn en el plano del perfil, rb en profundidad)."""
    T, N, B, comp = marcos(C)
    rn = np.asarray(rn) * comp
    n = len(C)
    verts = []
    for i in range(n):
        for k in range(lados):
            a = 2 * math.pi * k / lados
            verts.append(C[i] + rn[i] * math.cos(a) * N[i] + rb[i] * math.sin(a) * B[i])
    caras = []
    for i in range(n - 1):
        for k in range(lados):
            k2 = (k + 1) % lados
            caras.append((i * lados + k, i * lados + k2, (i + 1) * lados + k2, (i + 1) * lados + k))
    verts.append(C[0])
    verts.append(C[-1])
    a0, a1 = n * lados, n * lados + 1
    for k in range(lados):
        k2 = (k + 1) % lados
        caras.append((a0, k2, k))
        caras.append((a1, (n - 1) * lados + k, (n - 1) * lados + k2))
    return _objeto(nombre, verts, caras, suave)


def bisagra(h, d, e, delta0, y0, lado, delta=None):
    """Lámina abatida alrededor de una línea del plano del perfil.

    En reposo (delta = delta0) la proyección lateral de cada punto es él mismo:
    la silueta de perfil no cambia con la apertura elegida. Con otra delta la
    lámina gira como pieza rígida alrededor de la línea (h, d).
    """
    h = np.array(h, dtype=float)
    d = np.array(d, dtype=float)
    e = np.array(e, dtype=float)
    delta = delta0 if delta is None else delta
    c0 = math.cos(math.radians(delta0))
    cd, sd = math.cos(math.radians(delta)), math.sin(math.radians(delta))

    def mapa(p):
        v = np.asarray(p, dtype=float) - h
        a, s = v @ d, (v @ e) / c0
        q = h + a * d + s * cd * e
        return np.array([q[0], lado * max(0.0, y0 + s * sd), q[1]])

    return mapa


PERFILES = {
    "lente": lambda u: math.sqrt(max(0.0, 4 * u * (1 - u))),
    "rombo": lambda u: 1 - abs(2 * u - 1),
    "lamina": lambda u: 1.0,
}


def hoja(nombre, sup_px, inf_px, mapa, n=24, m=6, perfil="lente", grosor=0.06, suave=True,
         suavizado=2):
    """Pluma: superficie entre dos bordes, con grosor según el perfil."""
    sup = remuestrear(Ps(sup_px), n, suavizado)
    inf = remuestrear(Ps(inf_px), n, suavizado)
    o = mapa(sup[n // 2])
    nrm = np.cross(mapa(sup[n // 2] + np.array([0.1, 0.0])) - o, mapa(sup[n // 2] + np.array([0.0, 0.1])) - o)
    nrm /= np.linalg.norm(nrm)
    g = PERFILES[perfil]
    arriba, abajo = [], []
    for i in range(n):
        afil = 1.0 if perfil == "lamina" else min(1.0, 0.25 + 3.0 * i / n)
        for j in range(m + 1):
            u = j / m
            b = mapa(sup[i] * (1 - u) + inf[i] * u)
            off = nrm * grosor * g(u) * afil
            arriba.append(b + off)
            abajo.append(b - off)
    verts = arriba + abajo
    k = (m + 1)
    base = len(arriba)
    caras = []
    for i in range(n - 1):
        for j in range(m):
            a, b, c, dd = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j
            caras.append((a, b, c, dd))
            caras.append((base + a, base + dd, base + c, base + b))
        for j in (0, m):  # cantos
            a, dd = i * k + j, (i + 1) * k + j
            caras.append((a, dd, base + dd, base + a))
    for i in (0, n - 1):  # punta y raíz
        for j in range(m):
            a, b = i * k + j, i * k + j + 1
            caras.append((a, b, base + b, base + a))
    return _objeto(nombre, verts, caras, suave)


def toro(nombre, centro, normal, R, r, nu=20, nv=8):
    normal = np.array(normal, dtype=float)
    normal /= np.linalg.norm(normal)
    aux = np.array([0.0, 0.0, 1.0]) if abs(normal[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    a1 = np.cross(normal, aux)
    a1 /= np.linalg.norm(a1)
    a2 = np.cross(normal, a1)
    verts, caras = [], []
    for i in range(nu):
        t = 2 * math.pi * i / nu
        rad = math.cos(t) * a1 + math.sin(t) * a2
        for j in range(nv):
            f = 2 * math.pi * j / nv
            verts.append(np.array(centro) + rad * (R + r * math.cos(f)) + normal * r * math.sin(f))
    for i in range(nu):
        for j in range(nv):
            i2, j2 = (i + 1) % nu, (j + 1) % nv
            caras.append((i * nv + j, i2 * nv + j, i2 * nv + j2, i * nv + j2))
    return _objeto(nombre, verts, caras, True)


def anclas_ventosas():
    """Para cada ventosa: índice del eje en reposo y desplazamiento ventral relativo."""
    C, r, _, _ = eje_cuerpo()
    _, N, _, comp = marcos(C)
    r = r * comp
    res = []
    for x, y, diam in VENTOSAS:
        p = np.array([P(x, y)[0], 0.0, P(x, y)[1]])
        i = int(np.argmin(np.linalg.norm(C - p, axis=1)))
        res.append((i, float((p - C[i]) @ N[i]) / r[i], diam / ESC))
    return res


_MAT = {}


def material_gris():
    if "gris" not in _MAT or _MAT["gris"].name not in bpy.data.materials:
        mat = bpy.data.materials.new("arcilla")
        if mat.node_tree is None:
            mat.use_nodes = True
        for nodo in mat.node_tree.nodes:
            if nodo.type == "BSDF_PRINCIPLED":
                nodo.inputs["Base Color"].default_value = (0.36, 0.36, 0.36, 1.0)
                nodo.inputs["Roughness"].default_value = 0.75
        _MAT["gris"] = mat
    return _MAT["gris"]


# ----------------------------------------------------------------------------
# Los tres conceptos
def _alas_y_cola(pref, ala, cola, fundida, pose):
    pose = pose or {}
    objs = []
    for lado, etiqueta in ((1, "izq"), (-1, "der")):
        for i, pl in enumerate(ALA):
            sup, inf = list(pl["sup"]), list(pl["inf"])
            if fundida:
                sup.append(RAIZ_FUNDIDA[i]["sup"])
                inf.append(RAIZ_FUNDIDA[i]["inf"])
            d0 = ala["delta"][i]
            mapa = bisagra(**BISAGRA_ALA, delta0=d0, y0=ala["y0"], lado=lado,
                           delta=d0 + pose.get("ala", 0.0))
            objs.append(hoja(f"{pref}.ala.{etiqueta}.{i + 1}", sup, inf, mapa, **ala["hoja"]))
        for i, pl in enumerate(COLA):
            d0 = cola["delta"][i]
            mapa = bisagra(**BISAGRA_COLA, delta0=d0, y0=cola["y0"], lado=lado,
                           delta=d0 + pose.get("cola", 0.0))
            objs.append(hoja(f"{pref}.cola.{etiqueta}.{i + 1}", pl["sup"], pl["inf"], mapa, **cola["hoja"]))
    return objs


def construir_a(pose=None):
    """A · Escultórica: una sola masa continua pico-cuerpo-tentáculo; alas y cola fundidas."""
    pose = pose or {}
    C, r, rb, _ = eje_cuerpo(pose=pose)
    Ch, rh = eje_cabeza()
    cabeza = barrido("A.cabeza", Ch, rh, rh * 0.9, lados=28)
    k = int(np.argmax(Ch[:, 0] < P(765, 0)[0]))
    pico = barrido("A.pico", Ch[:k], rh[:k] * 0.97, rh[:k] * 0.87, lados=24)
    girar_cabeza([cabeza, pico], pose.get("cabeza", 0.0))
    cuerpo = barrido("A.cuerpo", C, r, rb, lados=28)
    punta = barrido("A.punta", C[-16:], r[-16:], rb[-16:], lados=20)
    # Una sola piel: cabeza y cuerpo se funden por vóxeles y se alisan (sin costura en el cuello).
    with bpy.context.temp_override(active_object=cuerpo, selected_editable_objects=[cuerpo, cabeza]):
        bpy.ops.object.join()
    cuerpo.name = "A.masa"
    rem = cuerpo.modifiers.new("fundir", "REMESH")
    rem.mode = "VOXEL"
    rem.voxel_size = 0.028
    rem.use_smooth_shade = True
    sua = cuerpo.modifiers.new("alisar", "SMOOTH")
    sua.factor = 0.5
    sua.iterations = 14
    objs = [cuerpo, pico, punta]
    _, N, B, comp = marcos(C)
    r = r * comp
    for k, (i, frac, diam) in enumerate(anclas_ventosas()):
        cos_t = max(-0.95, min(0.95, frac))
        sen_t = math.sqrt(1 - cos_t * cos_t)
        for lado in (1, -1):
            nrm = cos_t * N[i] + lado * sen_t * B[i]
            centro = C[i] + r[i] * cos_t * N[i] + lado * rb[i] * sen_t * B[i]
            objs.append(toro(f"A.ventosa.{k}.{'i' if lado > 0 else 'd'}", centro, nrm,
                             diam * 0.36, diam * 0.09))
    objs += _alas_y_cola(
        "A",
        {"delta": [24, 24, 24], "y0": 0.30, "hoja": dict(n=26, m=6, perfil="lente", grosor=0.075)},
        {"delta": [35, 35], "y0": 0.0, "hoja": dict(n=22, m=6, perfil="lente", grosor=0.06)},
        True, pose)
    return objs


def construir_b(pose=None):
    """B · Lámina plegada: una hoja con pliegue dorsal (sección en V invertida) y plumas-placa."""
    pose = pose or {}
    m, K = 6, 0.55

    def plegada(nombre, C, r):
        _, N, B, comp = marcos(C)
        r = r * comp
        verts, caras = [], []
        for lado in (1, -1):
            base = len(verts)
            for i in range(len(C)):
                for j in range(m + 1):
                    u = 1 - 2 * j / m          # +1 ventral ... -1 dorsal
                    w = (u + 1) / 2             # 0 en el pliegue dorsal, 1 en el borde ventral
                    verts.append(C[i] + N[i] * r[i] * u + B[i] * lado * K * r[i] * w)
            for i in range(len(C) - 1):
                for j in range(m):
                    a = base + i * (m + 1) + j
                    caras.append((a, a + 1, a + m + 2, a + m + 1))
        ob = _objeto(nombre, verts, caras, False)
        sol = ob.modifiers.new("grosor", "SOLIDIFY")
        sol.thickness = 0.03
        sol.offset = 0.0
        return ob

    C, r, _, _ = eje_cuerpo(pose=pose)
    cuerpo = plegada("B.cuerpo", C, r)
    cabeza = plegada("B.cabeza", *eje_cabeza())
    girar_cabeza([cabeza], pose.get("cabeza", 0.0))
    # Ventosas: perforaciones pasantes (el anillo del isotipo como hueco real).
    cortes = []
    for k, (x, y, diam) in enumerate(VENTOSAS):
        px, pz = P(x, y)
        me = bpy.data.meshes.new(f"B.corte.{k}")
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=diam / ESC * 0.36,
                              radius2=diam / ESC * 0.36, depth=3.0)
        bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                         matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "X"))
        bmesh.ops.translate(bm, verts=bm.verts, vec=(px, 0.0, pz))
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.hide_render = True
        ob.display_type = "WIRE"
        cortes.append(ob)
    if not (pose.get("rizo") or pose.get("vaiven")):
        for ob in cortes:
            bo = cuerpo.modifiers.new(ob.name, "BOOLEAN")
            bo.operation = "DIFFERENCE"
            bo.object = ob
            bo.solver = "EXACT"
    objs = [cuerpo, cabeza] + _alas_y_cola(
        "B",
        {"delta": [18, 25, 32], "y0": 0.04, "hoja": dict(n=26, m=1, perfil="lamina", grosor=0.015, suave=False)},
        {"delta": [40, 28], "y0": 0.04, "hoja": dict(n=22, m=1, perfil="lamina", grosor=0.015, suave=False)},
        False, pose)
    return objs


def construir_c(pose=None):
    """C · Facetas y segmentos: cuerpo de pocos planos, tentáculo en 7 cuentas + garra, alas flotantes."""
    pose = pose or {}
    C, r, rb, i_t = eje_cuerpo(pose=pose)
    objs = []
    # Cabeza y cuerpo: pocas estaciones, sección hexagonal, sombreado plano.
    sel = [0, 4, 7, 9, 12, 15, 19]
    Ch = np.array([[P(CABEZA[k][0], CABEZA[k][1])[0], 0.0, P(CABEZA[k][0], CABEZA[k][1])[1]] for k in sel])
    rh = np.array([CABEZA[k][2] / ESC for k in sel])
    cabeza = barrido("C.cabeza", Ch, rh, rh * 0.95, lados=6, suave=False)
    girar_cabeza([cabeza], pose.get("cabeza", 0.0))
    objs.append(cabeza)
    idx = [0, int(i_t * 0.3), int(i_t * 0.55), int(i_t * 0.8), i_t, min(len(C) - 1, i_t + 5)]
    rr, rrb = r[idx].copy(), rb[idx].copy()
    rr[-1] *= 0.6
    rrb[-1] *= 0.6
    objs.append(barrido("C.cuerpo", C[idx], rr, rrb, lados=6, suave=False))
    # Tentáculo: 7 cuentas (una por ventosa del isotipo) y una garra final.
    seg = np.linalg.norm(np.diff(C[i_t:], axis=0), axis=1)
    s = np.concatenate(([0.0], np.cumsum(seg)))
    pesos = np.array([1.0, 0.97, 0.93, 0.88, 0.8, 0.7, 0.58, 0.5])
    cortes = np.concatenate(([0.0], np.cumsum(pesos) / pesos.sum())) * s[-1]

    def en(sv):
        return np.array([np.interp(sv, s, C[i_t:, k]) for k in range(3)]), float(np.interp(sv, s, r[i_t:]))

    for k in range(8):
        s0, s1 = cortes[k], cortes[k + 1]
        ext = (s1 - s0) * 0.12
        if k < 7:
            pts = [en(max(0.0, s0 - ext)), en((s0 + s1) / 2), en(min(s[-1], s1 + ext))]
            rad = np.array([pts[1][1] * 0.6, pts[1][1] * 1.02, pts[1][1] * 0.6])
        else:
            pts = [en(s0 - ext), en((s0 + s1) / 2), en(s1)]
            rad = np.array([pts[0][1] * 0.9, pts[1][1] * 0.9, 0.01])
        cc = np.array([p[0] for p in pts])
        objs.append(barrido(f"C.cuenta.{k + 1}", cc, rad, rad * 0.92, lados=6, suave=False))
    objs += _alas_y_cola(
        "C",
        {"delta": [24, 24, 24], "y0": 0.80,
         "hoja": dict(n=7, m=2, perfil="rombo", grosor=0.10, suave=False, suavizado=0)},
        {"delta": [35, 35], "y0": 0.25,
         "hoja": dict(n=7, m=2, perfil="rombo", grosor=0.09, suave=False, suavizado=0)},
        False, pose)
    return objs


CONSTRUIR = {"a": construir_a, "b": construir_b, "c": construir_c}
NOMBRES = {"a": "A escultorica", "b": "B lamina plegada", "c": "C facetas y segmentos"}


# ----------------------------------------------------------------------------
# Escena, cámara y render
def preparar_escena(res=640, muestras=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _MAT.clear()
    _TXT.clear()
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = muestras
    sc.cycles.use_denoising = False
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.world = _mundo("mundo", 0.75, 0.32)
    cam_d = bpy.data.cameras.new("camara")
    cam_d.type = "ORTHO"
    cam_d.clip_end = 200
    cam = bpy.data.objects.new("camara", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    sol_d = bpy.data.lights.new("sol", "SUN")
    sol_d.energy = 1.9
    sol_d.angle = math.radians(12)
    sol = bpy.data.objects.new("sol", sol_d)
    sc.collection.objects.link(sol)
    return sc


def _mundo(nombre, gris, fuerza):
    w = bpy.data.worlds.new(nombre)
    if w.node_tree is None:
        w.use_nodes = True
    for nodo in w.node_tree.nodes:
        if nodo.type == "BACKGROUND":
            nodo.inputs[0].default_value = (gris, gris, gris, 1.0)
            nodo.inputs[1].default_value = fuerza
    return w


def direccion(giro, elev=0.0):
    """giro 0 = perfil derecho (pico a la derecha); 90 = de frente; 270 = desde atrás."""
    g, e = math.radians(giro), math.radians(elev)
    return (math.sin(g) * math.cos(e), -math.cos(g) * math.cos(e), math.sin(e))


def render_vista(sc, dire, ruta, escala=10.24, res=640):
    d = Vector(dire).normalized()
    cam = sc.camera
    cam.location = d * 60
    q = (-d).to_track_quat("-Z", "Y")
    cam.rotation_euler = q.to_euler()
    cam.data.ortho_scale = escala
    luz = (d + (q @ Vector((0, 1, 0))) * 0.8 - (q @ Vector((1, 0, 0))) * 0.6).normalized()
    sol = bpy.data.objects["sol"]
    sol.rotation_euler = (-luz).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = sc.render.resolution_y = res
    sc.render.filepath = ruta
    bpy.ops.render.render(write_still=True, scene=sc.name)


def limpiar(objs):
    for ob in objs:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    for ob in [o for o in bpy.data.objects if ".corte." in o.name]:
        bpy.data.objects.remove(ob, do_unlink=True)


# ----------------------------------------------------------------------------
# Imágenes (numpy; fila 0 = arriba)
def leer(ruta, lado=None):
    img = bpy.data.images.load(ruta, check_existing=False)
    if lado and tuple(img.size) != (lado, lado):
        img.scale(lado, lado)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def guardar(rgb, ruta):
    h, w = rgb.shape[:2]
    a = np.ones((h, w, 4), dtype=np.float32)
    a[..., :3] = np.clip(rgb, 0, 1)
    img = bpy.data.images.new("lamina", w, h, alpha=False)
    img.pixels.foreach_set(a[::-1].ravel())
    img.filepath_raw = ruta
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def lienzo(w, h, gris=1.0):
    return np.full((h, w, 3), gris, dtype=np.float32)


def sobre(fondo_rgb, rgba):
    a = rgba[..., 3:4]
    return rgba[..., :3] * a + fondo_rgb * (1 - a)


def cuadricula(lado, escala=10.24, gris=0.955):
    """Fondo con una línea cada unidad (100 px del isotipo) y ejes por el origen."""
    f = lienzo(lado, lado, gris)
    paso = lado / escala
    c = lado / 2
    for k in range(-6, 7):
        p = int(round(c + k * paso))
        if 0 <= p < lado:
            v = 0.80 if k == 0 else 0.91
            f[p, :, :] = v
            f[:, p, :] = v
    return f


def tinta_isotipo(lado):
    a = leer("/work/ref/colibri-negro.png", lado)
    return ((a[..., 3] > 0.5) & (a[..., :3].mean(axis=2) < 0.5))


def comparar_perfil(ruta_perfil, lado=640):
    """Superpone la silueta lateral (alfa del render) al isotipo. Devuelve (imagen, IoU, falta, sobra).

    Negro: coinciden. Rojo: tinta del isotipo que el volumen no cubre. Azul: volumen fuera del isotipo.
    """
    iso = tinta_isotipo(lado)
    vol = leer(ruta_perfil, lado)[..., 3] > 0.5
    img = lienzo(lado, lado)
    img[iso & vol] = (0.08, 0.08, 0.08)
    img[iso & ~vol] = (0.90, 0.22, 0.18)
    img[~iso & vol] = (0.20, 0.45, 0.95)
    union = float((iso | vol).sum())
    return img, float((iso & vol).sum()) / union, float((iso & ~vol).sum()) / float(iso.sum()), \
        float((~iso & vol).sum()) / float(iso.sum())


def reducir(a, factor):
    """Reducción por promedio de bloques (factor entero)."""
    h, w = a.shape[0] // factor * factor, a.shape[1] // factor * factor
    b = a[:h, :w].reshape(h // factor, factor, w // factor, factor, -1).mean(axis=(1, 3))
    return b if a.ndim == 3 else b[..., 0]


_TXT = {}


def texto(cadena, alto=13):
    """Máscara (h, w) de un rótulo, renderizado con la fuente incorporada de Blender."""
    clave = (cadena, alto)
    if clave in _TXT:
        return _TXT[clave]
    if "rotulos" not in bpy.data.scenes:
        st = bpy.data.scenes.new("rotulos")
        st.render.engine = "CYCLES"
        st.cycles.device = "CPU"
        st.cycles.samples = 8
        st.cycles.use_denoising = False
        st.render.threads_mode = "FIXED"
        st.render.threads = 2
        st.render.film_transparent = False
        st.view_settings.view_transform = "Standard"
        st.render.image_settings.file_format = "PNG"
        st.world = _mundo("blanco", 1.0, 1.0)
        cd = bpy.data.cameras.new("cam_rotulos")
        cd.type = "ORTHO"
        co = bpy.data.objects.new("cam_rotulos", cd)
        st.collection.objects.link(co)
        st.camera = co
        td = bpy.data.curves.new("rotulo", "FONT")
        to = bpy.data.objects.new("rotulo", td)
        st.collection.objects.link(to)
        mat = bpy.data.materials.new("tinta")
        if mat.node_tree is None:
            mat.use_nodes = True
        for nodo in mat.node_tree.nodes:
            if nodo.type == "BSDF_PRINCIPLED":
                nodo.inputs["Base Color"].default_value = (0, 0, 0, 1)
                nodo.inputs["Roughness"].default_value = 1.0
        td.materials.append(mat)
    st = bpy.data.scenes["rotulos"]
    ancho, h = 640, int(alto * 1.7)
    to = bpy.data.objects["rotulo"]
    to.data.body = cadena
    to.data.size = alto / 100.0
    st.camera.data.ortho_scale = ancho / 100.0
    st.camera.location = (ancho / 200.0, alto / 100.0 * 0.32, 5.0)
    st.render.resolution_x, st.render.resolution_y = ancho, h
    st.render.filepath = f"{SALIDA}/_rotulo.png"
    bpy.ops.render.render(write_still=True, scene=st.name)
    img = bpy.data.images.load(st.render.filepath, check_existing=False)
    a = np.empty(ancho * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    m = np.clip((1.0 - a.reshape(h, ancho, 4)[::-1, :, :3].mean(axis=2)) * 1.15, 0, 1)
    cols = np.flatnonzero(m.max(axis=0) > 0.2)
    m = m[:, : (cols.max() + 3 if len(cols) else 4)]
    _TXT[clave] = m
    return m


def rotular(img, cadena, x, y, alto=13, color=(0.12, 0.12, 0.12), fondo=None):
    m = texto(cadena, alto)
    h = min(m.shape[0], img.shape[0] - y)
    w = min(m.shape[1], img.shape[1] - x)
    if h <= 0 or w <= 0:
        return
    zona = img[y:y + h, x:x + w]
    if fondo is not None:
        zona[:] = zona * 0.15 + np.array(fondo) * 0.85
    mm = m[:h, :w, None]
    zona[:] = zona * (1 - mm) + np.array(color) * mm


def pegar(img, trozo, x, y):
    h, w = trozo.shape[:2]
    img[y:y + h, x:x + w] = trozo


def asegurar(ruta):
    os.makedirs(ruta, exist_ok=True)
