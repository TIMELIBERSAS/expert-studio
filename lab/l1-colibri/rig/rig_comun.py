# Rig experimental del colibrí (ES-0023): esqueleto desde la geometría, pesos, poses y medidas.
# Todo se deriva del GLB de entrada y de CONFIG, para poder reaplicarlo a la malla V2.
# Escena: +X hacia el pico, +Z arriba, Y lateral (ala izquierda en +Y). 1 unidad = viewBox de 400 u del isotipo.
import heapq
import math

import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

FPS = 24
PIEZAS = ("cuerpo", "ala_izq", "ala_der", "cola", "ventosas")
Y = (0.0, 1.0, 0.0)

# Hitos en coordenadas de escena. Salen de puntos del isotipo que ya usa colibri_malla.py
# (x = (X-250)/400, z = (230-Y)/400): HOMBRO (279, 237), PUNTA_ALA (78, 120), T_TENT (292, 272),
# PUNTA_TENT (269.8, 399.6), raíz de la cola (262, 253) y punto medio de sus dos puntas.
CONFIG = dict(
    hombro=(0.0725, 0.0, -0.0175),
    punta_ala=(-0.43, 0.0, 0.275),
    base_tentaculo=(0.105, 0.0, -0.105),
    punta_tentaculo=(0.0495, 0.0, -0.424),
    cola_base=(0.03, 0.0, -0.0575),
    cola_punta=(-0.35, 0.0, -0.44),
    # fracciones de la línea media entre la base del tentáculo (0) y la punta del pico (1)
    f_medio=0.16, f_cuello=0.31, f_cabeza=0.42,
    n_tentaculo=8, afinado_tentaculo=0.9,      # cada hueso mide 0,9 del anterior
    u_ala=(0.0, 0.38, 0.70, 1.0),              # hombro, ala_01, ala_02 a lo largo de la envergadura
    q_cola=(0.0, 0.45, 1.0),
    ancho_mezcla=0.6,                          # semiancho de mezcla en cada articulación (fracción del hueso corto)
    ancho_mezcla_cuello=1.0,
)


def rad(g):
    return math.radians(g)


def suave(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


# ---------- entrada ----------

def limpiar():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    for bloque in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions, bpy.data.cameras, bpy.data.lights):
        for x in list(bloque):
            bloque.remove(x)


def importar(ruta, normales=False):
    """Importa el GLB, identifica las piezas por nombre, las suelda y les da nombres estables.

    normales=True conserva las normales personalizadas del GLB (la V2 las trae fundidas en la unión ala-cuerpo)."""
    limpiar()
    bpy.ops.import_scene.gltf(filepath=ruta)
    piezas, cuenta = {}, {}
    for ob in list(bpy.data.objects):
        if ob.type != "MESH":
            continue
        for k in PIEZAS:
            if ob.name == k or ("_" + k + "_") in ob.name or ob.name.endswith("_" + k):
                piezas[k] = ob
    if "cuerpo" not in piezas:
        raise SystemExit("El GLB no trae una pieza con «cuerpo» en el nombre")
    for k, ob in piezas.items():
        me = ob.data
        n0 = len(me.vertices)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bm.to_mesh(me)
        bm.free()
        if not normales:
            if "custom_normal" in me.attributes:
                me.attributes.remove(me.attributes["custom_normal"])
            me.shade_smooth()
        ob.name = me.name = "colibri_" + k
        cuenta[k] = dict(vertices_glb=n0, vertices_soldados=len(me.vertices),
                         triangulos=sum(len(p.vertices) - 2 for p in me.polygons))
    return piezas, cuenta


def coords(me):
    a = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def aristas(me):
    a = np.empty(len(me.edges) * 2, dtype=np.int32)
    me.edges.foreach_get("vertices", a)
    return a.reshape(-1, 2)


def triangulos(me):
    me.calc_loop_triangles()
    a = np.empty(len(me.loop_triangles) * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", a)
    return a.reshape(-1, 3)


# ---------- línea media del cuerpo ----------

def geodesica(V, E, origen):
    """Distancia por aristas desde un vértice (Dijkstra)."""
    ady = [[] for _ in range(len(V))]
    L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1)
    for (a, b), l in zip(E.tolist(), L.tolist()):
        ady[a].append((b, l))
        ady[b].append((a, l))
    d = [math.inf] * len(V)
    d[origen] = 0.0
    cola = [(0.0, origen)]
    while cola:
        x, i = heapq.heappop(cola)
        if x > d[i]:
            continue
        for j, l in ady[i]:
            if x + l < d[j]:
                d[j] = x + l
                heapq.heappush(cola, (x + l, j))
    return np.array(d)


def linea_media(V, d, n=72, plano=True):
    """Centroides de bandas de igual distancia geodésica a la punta del tentáculo.

    Devuelve los puntos, su distancia geodésica media y su longitud de arco acumulada.
    """
    bordes = np.linspace(0, d.max(), n + 1)
    c, dm = [V[int(np.argmin(d))]], [0.0]
    for k in range(n):
        m = (d >= bordes[k]) & (d <= bordes[k + 1])
        if m.sum() >= 3:
            c.append(V[m].mean(0))
            dm.append(float(d[m].mean()))
    c.append(V[int(np.argmax(d))])
    dm.append(float(d.max()))
    c = np.array(c)
    c[1:-1] = 0.25 * c[:-2] + 0.5 * c[1:-1] + 0.25 * c[2:]
    if plano:
        c[:, 1] = 0.0                               # cuerpo simétrico (V1): la línea media vive en el plano y=0
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    return c, np.array(dm), s


def punto(c, s, x):
    return np.array([np.interp(x, s, c[:, k]) for k in range(3)])


# ---------- esqueleto ----------

def analizar(piezas, cfg=CONFIG):
    """Geometría -> articulaciones y parámetros por vértice (s en el cuerpo, u en alas, q en cola)."""
    G = dict(cfg=cfg)
    V = coords(piezas["cuerpo"].data)
    E = aristas(piezas["cuerpo"].data)
    i0 = int(np.argmin(np.linalg.norm(V - np.array(cfg["punta_tentaculo"]), axis=1)))
    d = geodesica(V, E, i0)
    if not np.isfinite(d).all():
        raise SystemExit("El cuerpo no es una sola pieza conexa: %d vértices sin alcanzar" % (~np.isfinite(d)).sum())
    c, dm, s = linea_media(V, d)
    sv = np.interp(d, dm, s)
    fino = np.linspace(0, s[-1], 2000)
    pf = np.array([punto(c, s, x) for x in fino])
    sT = float(fino[np.argmin(np.linalg.norm(pf - np.array(cfg["base_tentaculo"]), axis=1))])
    Lc = s[-1] - sT
    sM, sN, sH = sT + cfg["f_medio"] * Lc, sT + cfg["f_cuello"] * Lc, sT + cfg["f_cabeza"] * Lc
    n, r = cfg["n_tentaculo"], cfg["afinado_tentaculo"]
    lon = np.array([r ** i for i in range(n)])
    lon = lon / lon.sum() * sT
    st = sT - np.r_[0.0, np.cumsum(lon)]            # sT ... 0 (base -> punta)
    st[-1] = 0.0
    G.update(s_cuerpo=sv, linea=c, linea_s=s, sT=sT, sM=sM, sN=sN, sH=sH, s_pico=float(s[-1]), s_tent=st)
    P = lambda x: punto(c, s, x)
    H = []                                          # (nombre, cabeza, cola, padre, conectado, deforma)
    N = P(sN)
    H.append(("raiz", N, N + np.array([0, 0, 0.06]), None, False, False))
    H.append(("columna_01", N, P(sM), "raiz", False, True))
    H.append(("columna_02", P(sM), P(sT), "columna_01", True, True))
    H.append(("cuello", N, P(sH), "columna_01", False, True))
    H.append(("cabeza", P(sH), P(s[-1]), "cuello", True, True))
    # alas
    for lado, nom in ((1, "ala_izq"), (-1, "ala_der")):
        if nom not in piezas:
            continue
        W = coords(piezas[nom].data)
        S = np.array(cfg["hombro"])
        ds = np.array(cfg["punta_ala"]) - S
        ds[1] = 0.0
        ds /= np.linalg.norm(ds)
        proy = (W - S) @ ds
        L = float(proy.max())
        u = proy / L
        J = []
        for uk in cfg["u_ala"]:
            m = np.abs(u - uk) < 0.05
            J.append(np.r_[(S + ds * uk * L)[0], W[m, 1].mean(), (S + ds * uk * L)[2]])
        G["u_" + nom] = u
        ant = "columna_01"
        for k, hn in enumerate(("hombro", "01", "02")):
            H.append(("%s_%s" % (nom, hn), J[k], J[k + 1], ant, k > 0, True))
            ant = "%s_%s" % (nom, hn)
    if "cola" in piezas:
        W = coords(piezas["cola"].data)
        B, T = np.array(cfg["cola_base"]), np.array(cfg["cola_punta"])
        dq = (T - B) / np.linalg.norm(T - B)
        proy = (W - B) @ dq
        L = float(proy.max())
        G["q_cola"] = proy / L
        J = [B + dq * qk * L for qk in cfg["q_cola"]]
        H.append(("cola_01", J[0], J[1], "columna_02", False, True))
        H.append(("cola_02", J[1], J[2], "cola_01", True, True))
    ant = "columna_02"
    G["tent"] = []
    for i in range(n):
        nom = "tentaculo_%02d" % (i + 1)
        H.append((nom, P(st[i]), P(st[i + 1]), ant, True, True))
        G["tent"].append(nom)
        ant = nom
    G["huesos"] = H
    G["nombres"] = [h[0] for h in H]
    return G


def crear_esqueleto(G):
    arm = bpy.data.armatures.new("colibri_esqueleto")
    ob = bpy.data.objects.new("colibri_rig", arm)
    bpy.context.scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for nom, cab, col, padre, con, defo in G["huesos"]:
        b = arm.edit_bones.new(nom)
        b.head, b.tail = Vector(cab), Vector(col)
        if padre:
            b.parent = arm.edit_bones[padre]
            b.use_connect = con
        b.use_deform = defo
        b.align_roll(Vector(Y))
    bpy.ops.object.mode_set(mode="OBJECT")
    ejes(G, ob)
    return ob


def ejes(G, arm):
    """Por hueso: d (dirección) y h (perpendicular a d dentro del plano de perfil: girar sobre h mueve hacia ±Y)."""
    G["ejes"] = {}
    eje = G.get("cfg", {}).get("eje_aleteo")        # V2: las alas baten alrededor del eje del pivote, no de h
    for b in arm.data.bones:
        d = (b.tail_local - b.head_local).normalized()
        h = Vector(Y).cross(d)
        h = h.normalized() if h.length > 1e-6 else Vector((1, 0, 0))
        f = tuple(eje) if (eje and b.name.startswith("ala")) else tuple(h)
        G["ejes"][b.name] = dict(d=tuple(d), h=tuple(h), f=f, largo=b.length, cabeza=tuple(b.head_local))


# ---------- pesos ----------

def pesos_automaticos(arm, piezas):
    """Pesos por calor de hueso de Blender (ARMATURE_AUTO), pieza a pieza para saber cuál falla."""
    for ob in piezas.values():
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        arm.select_set(True)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")


def leer_pesos(ob, nombres):
    idx = {vg.index: nombres.index(vg.name) for vg in ob.vertex_groups if vg.name in nombres}
    W = np.zeros((len(ob.data.vertices), len(nombres)))
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in idx:
                W[v.index, idx[g.group]] = g.weight
    return W


def escribir_pesos(ob, W, nombres):
    ob.vertex_groups.clear()
    for j, n in enumerate(nombres):
        nz = np.nonzero(W[:, j] > 0)[0]
        if len(nz) == 0:
            continue
        vg = ob.vertex_groups.new(name=n)
        for i in nz.tolist():
            vg.add([i], float(W[i, j]), "REPLACE")


def limitar(W, k=4, umbral=1e-3):
    """Como mucho k influencias por vértice, sin pesos residuales, normalizado."""
    W = np.where(W < umbral, 0.0, W)
    if W.shape[1] > k:
        corte = -np.sort(-W, axis=1)[:, k - 1:k]
        W = np.where(W >= corte, W, 0.0)
        # empates exactos en el corte: se quitan sobrantes de izquierda a derecha
        for i in np.nonzero((W > 0).sum(1) > k)[0]:
            for j in np.argsort(W[i])[: (W[i] > 0).sum() - k]:
                W[i, j] = 0.0
    t = W.sum(1, keepdims=True)
    return np.divide(W, t, out=np.zeros_like(W), where=t > 0)


def pesos_cadena(t, nodos, ancho):
    """Reparto a lo largo de una cadena: t por vértice, nodos crecientes [t0..tn] -> matriz (N, n)."""
    nodos = np.asarray(nodos, float)
    n = len(nodos) - 1
    an = np.broadcast_to(np.asarray(ancho, float), (n + 1,))     # un ancho por nodo (los extremos no se usan)
    W = np.zeros((len(t), n))
    for k in range(n):
        w = np.ones(len(t))
        if k > 0:
            b = an[k] * min(nodos[k] - nodos[k - 1], nodos[k + 1] - nodos[k])
            w *= suave((t - (nodos[k] - b)) / (2 * b))
        if k < n - 1:
            b = an[k + 1] * min(nodos[k + 1] - nodos[k], nodos[k + 2] - nodos[k + 1])
            w *= 1 - suave((t - (nodos[k + 1] - b)) / (2 * b))
        W[:, k] = w
    return W / W.sum(1, keepdims=True)


def conchas(me):
    """Componentes conexas de una malla (cada ventosa es una)."""
    padre = list(range(len(me.vertices)))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    for a, b in aristas(me).tolist():
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[ra] = rb
    r = np.array([raiz(i) for i in range(len(padre))])
    return [np.nonzero(r == k)[0] for k in np.unique(r)]


def pesos_corregidos(G, piezas, W_auto=None):
    """Pesos por código: cadena sobre la línea media (cuerpo), por envergadura (alas) y por concha (ventosas).

    Si se pasan los automáticos, cuello y cabeza se quedan con ellos (limpios de huesos ajenos): ahí midieron
    mejor que la cadena, porque la malla no tiene cuello y el calor reparte el giro en una zona más ancha.
    """
    nom = G["nombres"]
    col = {n: i for i, n in enumerate(nom)}
    a = G["cfg"]["ancho_mezcla"]
    out = {}
    # cuerpo: tentáculo (punta -> base), columna_02, columna_01, cuello, cabeza, en orden de s creciente
    cadena = list(reversed(G["tent"])) + ["columna_02", "columna_01", "cuello", "cabeza"]
    nodos = list(G["s_tent"][::-1]) + [G["sM"], G["sN"], G["sH"], G["s_pico"]]
    # El cuello es corto y la cabeza ancha: ahí la mezcla se abre a todo el hueso corto (hasta 3 influencias).
    anchos = [a] * (len(nodos) - 3) + [G["cfg"]["ancho_mezcla_cuello"]] * 2 + [a]
    Wc = pesos_cadena(G["s_cuerpo"], nodos, anchos)
    W = np.zeros((len(Wc), len(nom)))
    for k, n in enumerate(cadena):
        W[:, col[n]] = Wc[:, k]
    G["cuello_automatico"] = False
    if W_auto is not None:
        tronco = [col[n] for n in ("columna_01", "columna_02", "cuello", "cabeza")]
        Wh = np.zeros_like(W)
        Wh[:, tronco] = W_auto["cuerpo"][:, tronco]
        t = Wh.sum(1, keepdims=True)
        m = suave((G["s_cuerpo"] - G["sM"]) / (G["sN"] - G["sM"]))[:, None]
        if (t[m[:, 0] > 0] > 0.05).all():            # el calor cubrió toda la zona: se puede usar
            W = (1 - m) * W + m * Wh / np.maximum(t, 1e-9)
            G["cuello_automatico"] = True
    out["cuerpo"] = limitar(W)
    for ala in ("ala_izq", "ala_der"):
        if ala in piezas:
            Wc = pesos_cadena(np.clip(G["u_" + ala], 0, 1), G["cfg"]["u_ala"], a)
            W = np.zeros((len(Wc), len(nom)))
            for k, hn in enumerate(("hombro", "01", "02")):
                W[:, col["%s_%s" % (ala, hn)]] = Wc[:, k]
            out[ala] = limitar(W)
    if "cola" in piezas:
        q = np.clip(G["q_cola"], 0, 1)
        Wc = pesos_cadena(q, G["cfg"]["q_cola"], a)
        raiz = 1 - suave(q / 0.12)                   # la raíz de la cola se queda con el cuerpo
        W = np.zeros((len(Wc), len(nom)))
        W[:, col["cola_01"]] = Wc[:, 0] * (1 - raiz)
        W[:, col["cola_02"]] = Wc[:, 1] * (1 - raiz)
        W[:, col["columna_02"]] = raiz
        out["cola"] = limitar(W)
    if "ventosas" in piezas:
        Vc = coords(piezas["cuerpo"].data)
        Vv = coords(piezas["ventosas"].data)
        W = np.zeros((len(Vv), len(nom)))
        G["conchas"] = conchas(piezas["ventosas"].data)
        for ix in G["conchas"]:
            j = int(np.argmin(np.linalg.norm(Vc - Vv[ix].mean(0), axis=1)))
            W[ix] = out["cuerpo"][j]
        out["ventosas"] = W
    return out


# ---------- poses ----------

def giro_local(arm, nombre, giros):
    """Giros (eje en espacio del esqueleto, ángulo) aplicados en orden -> cuaternión local del hueso."""
    B = arm.data.bones[nombre].matrix_local.to_3x3()
    R = Matrix.Identity(3)
    for eje, ang in giros:
        R = Matrix.Rotation(ang, 3, Vector(eje)) @ R
    return (B.inverted() @ R @ B).to_quaternion()


def desplazamiento_local(arm, nombre, v):
    return arm.data.bones[nombre].matrix_local.to_3x3().inverted() @ Vector(v)


def posar(arm, pose=None):
    """pose: {hueso: dict(rot=[(eje, ángulo)], loc=(x, y, z))} en espacio del esqueleto. None = reposo."""
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    for n, p in (pose or {}).items():
        pb = arm.pose.bones[n]
        if "rot" in p:
            pb.rotation_quaternion = giro_local(arm, n, p["rot"])
        if "quat" in p:
            pb.rotation_quaternion = p["quat"]
        if "loc" in p:
            pb.location = desplazamiento_local(arm, n, p["loc"])
        if "loc_local" in p:
            pb.location = p["loc_local"]
    bpy.context.view_layer.update()


def evaluadas(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).data
    a = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def bvh(V, caras):
    return BVHTree.FromPolygons([tuple(p) for p in V.tolist()], caras, epsilon=0.0)


def caras_de(ob):
    return [tuple(p.vertices) for p in ob.data.polygons]


def volumen(V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)


def distancia_firmada(arbol, P):
    """Distancia de cada punto a la superficie; negativa si queda del lado interior de la cara más cercana."""
    out = np.empty(len(P))
    for i, p in enumerate(P.tolist()):
        loc, nor, _, dist = arbol.find_nearest(Vector(p))
        out[i] = dist if (Vector(p) - loc).dot(nor) >= 0 else -dist
    return out


RAYO = Vector((0.1371, 0.9827, 0.1243)).normalized()


def dentro(arbol, P):
    """Punto dentro de una malla cerrada: número impar de cruces de un rayo. No depende de las normales,
    así que aguanta caras plegadas (con la normal de la cara más cercana daba falsos positivos en la nuca)."""
    out = np.zeros(len(P), bool)
    for i, p in enumerate(P.tolist()):
        o, n = Vector(p), 0
        while n < 64:
            loc = arbol.ray_cast(o, RAYO)[0]
            if loc is None:
                break
            n += 1
            o = loc + RAYO * 1e-6
        out[i] = n % 2 == 1
    return out


class Medidor:
    """Guarda el reposo de cada pieza y mide cuánto se rompe una pose."""

    def __init__(self, G, piezas):
        self.G, self.piezas = G, piezas
        posar(G["arm"])
        self.V0 = {k: evaluadas(o) for k, o in piezas.items()}
        self.E = {k: aristas(o.data) for k, o in piezas.items()}
        self.T = {k: triangulos(o.data) for k, o in piezas.items()}
        self.C = {k: caras_de(o) for k, o in piezas.items()}
        self.L0 = {k: np.linalg.norm(self.V0[k][self.E[k][:, 0]] - self.V0[k][self.E[k][:, 1]], axis=1) for k in piezas}
        self.vol0 = volumen(self.V0["cuerpo"], self.T["cuerpo"])
        arbol = bvh(self.V0["cuerpo"], self.C["cuerpo"])
        self.d0 = {k: distancia_firmada(arbol, self.V0[k]) for k in piezas if k != "cuerpo"}
        self.in0 = {k: dentro(arbol, self.V0[k]) for k in piezas if k.startswith("ala")}
        s = G["s_cuerpo"]
        lt = G["s_tent"][0] - G["s_tent"][1]
        self.zona_base = np.abs(s - G["sT"]) < lt
        # pares de triángulos vecinos del cuerpo, para contar pliegues
        T, por_arista, pares = self.T["cuerpo"], {}, []
        for i, t in enumerate(T.tolist()):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                por_arista.setdefault((min(a, b), max(a, b)), []).append(i)
        pares = np.array([v for v in por_arista.values() if len(v) == 2])
        self.pares = pares
        self.dot0 = self._coseno(self.V0["cuerpo"])

    def _coseno(self, V):
        T = self.T["cuerpo"]
        n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)
        return (n[self.pares[:, 0]] * n[self.pares[:, 1]]).sum(1)

    def pliegues(self, V):
        """Pares de triángulos vecinos del cuerpo que en reposo forman menos de 90° y ahora más de 120°."""
        return int(((self.dot0 > 0) & (self._coseno(V) < -0.5)).sum())

    def estiramiento(self, k, V, mascara=None):
        E, L0 = self.E[k], self.L0[k]
        ok = L0 > 1e-9
        if mascara is not None:
            ok &= mascara[E[:, 0]] & mascara[E[:, 1]]
        r = np.linalg.norm(V[E[ok, 0]] - V[E[ok, 1]], axis=1) / L0[ok]
        return dict(min=round(float(r.min()), 3), p01=round(float(np.percentile(r, 1)), 3),
                    p99=round(float(np.percentile(r, 99)), 3), max=round(float(r.max()), 3),
                    fuera_de_25pct=int(((r < 0.75) | (r > 1.25)).sum()), aristas=int(ok.sum()))

    def por_vertice(self, k, V):
        """Desviación máxima de longitud de las aristas que tocan cada vértice (para pintar el fallo)."""
        E, L0 = self.E[k], self.L0[k]
        r = np.abs(np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1) / np.maximum(L0, 1e-9) - 1)
        out = np.zeros(len(V))
        np.maximum.at(out, E[:, 0], r)
        np.maximum.at(out, E[:, 1], r)
        return out

    def medir(self, pose):
        G, P = self.G, self.piezas
        posar(G["arm"], pose)
        V = {k: evaluadas(o) for k, o in P.items()}
        r = dict(cuerpo=self.estiramiento("cuerpo", V["cuerpo"]),
                 cuerpo_volumen=round(volumen(V["cuerpo"], self.T["cuerpo"]) / self.vol0, 4),
                 cuerpo_pliegues=self.pliegues(V["cuerpo"]),
                 base_tentaculo=self.estiramiento("cuerpo", V["cuerpo"], self.zona_base))
        arbol = bvh(V["cuerpo"], self.C["cuerpo"])
        for ala in ("ala_izq", "ala_der"):
            if ala in P:
                u = G["u_" + ala]
                d = np.abs(distancia_firmada(arbol, V[ala]))
                ad = dentro(arbol, V[ala])
                raiz = u < 0.12
                fuera = raiz & ~ad
                r[ala] = self.estiramiento(ala, V[ala])
                r[ala + "_hombro"] = dict(
                    estiramiento=self.estiramiento(ala, V[ala], u < 0.25),
                    vertices_raiz=int(raiz.sum()),
                    raiz_dentro_del_cuerpo=int(ad[raiz].sum()),
                    raiz_dentro_en_reposo=int(self.in0[ala][raiz].sum()),
                    raiz_al_aire_max=round(float(d[fuera].max()) if fuera.any() else 0.0, 4),
                    raiz_al_aire_max_reposo=round(float(np.abs(self.d0[ala])[raiz & ~self.in0[ala]].max())
                                                  if (raiz & ~self.in0[ala]).any() else 0.0, 4),
                    resto_dentro_del_cuerpo=int(ad[~raiz].sum()),
                    resto_dentro_en_reposo=int(self.in0[ala][~raiz].sum()))
        if "cola" in P:
            r["cola"] = self.estiramiento("cola", V["cola"])
        if "ventosas" in P:
            d = distancia_firmada(arbol, V["ventosas"])
            dd = np.abs(d - self.d0["ventosas"])
            r["ventosas"] = dict(estiramiento=self.estiramiento("ventosas", V["ventosas"]),
                                 cambio_distancia_al_cuerpo_max=round(float(dd.max()), 5),
                                 cambio_distancia_al_cuerpo_p99=round(float(np.percentile(dd, 99)), 5),
                                 hundidas_mas_que_en_reposo=int((d < self.d0["ventosas"] - 0.002).sum()),
                                 vertices=int(len(d)))
        return r, V


def pose_alas(G, grados):
    """Las dos alas abiertas «grados» respecto al reposo, solo desde el hombro (negativo las cierra)."""
    e = G["ejes"]
    return {"ala_izq_hombro": dict(rot=[(e["ala_izq_hombro"]["f"], rad(-grados))]),
            "ala_der_hombro": dict(rot=[(e["ala_der_hombro"]["f"], rad(grados))])}


def pose_tentaculo(G, grados, lateral=False):
    """El mismo giro en cada hueso del tentáculo: en el plano de perfil (positivo lo estira hacia atrás) o lateral."""
    return {n: dict(rot=[(G["ejes"][n]["h"] if lateral else Y, rad(grados))]) for n in G["tent"]}


def poses_de_prueba(G):
    """Poses extremas para medir los pesos (no son animación)."""
    P = {}
    P["tentaculo_enrosca"] = pose_tentaculo(G, -12)
    P["tentaculo_estira"] = pose_tentaculo(G, 12)
    P["tentaculo_lateral"] = pose_tentaculo(G, 12, True)
    P["alas_abajo"] = pose_alas(G, 100)
    P["cuello"] = {"cuello": dict(rot=[(Y, rad(18))]), "cabeza": dict(rot=[(Y, rad(14))])}
    return P
