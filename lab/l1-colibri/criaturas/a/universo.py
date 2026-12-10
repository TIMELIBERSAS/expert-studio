"""ES-0037 · el universo de TimeLiber como escena reutilizable (/work/criaturas/a/universo.py).

Fondo azul noche, cintas de luz violeta y azul, filamentos, destellos cálidos, cúpulas de cristal
con interior ámbar. Todo es geometría con emisión; la profundidad atmosférica se finge atenuando
la emisión con la distancia a la cámara (un volumen real no cabe en 600 s de CPU).

Uso desde otro script:
    import universo as un
    un.construir()                       # la escena fija, en coordenadas de mundo
    raiz, eje = un.ave("reposo")         # ÚNICO punto de cambio del ave (ver ave())
    pl = un.plato(pos, objetivo)         # marco local: cámara en -Y mirando a +Y hacia «objetivo»
    un.acabado(crudo, final)             # resplandor y viñeta sobre el PNG
"""
import math

import bpy
import numpy as np
from mathutils import Vector

import criatura_comun as cc
import conceptos_a as ca

NOCHE = (0.0016, 0.0030, 0.0125)
AZUL, VIOLETA, LILA = (0.05, 0.22, 1.0), (0.42, 0.12, 1.0), (0.75, 0.45, 1.0)
AMBAR, CALIDO = (1.0, 0.50, 0.14), (1.0, 0.72, 0.40)
NIEBLA = 46.0     # distancia a la que la emisión cae a 1/e
VELO = 30.0       # lo mismo para el velo de atmósfera sobre las cúpulas (superficies iluminadas)
BRUMA = (0.006, 0.008, 0.034)

# cúpulas: centro, radio, tipo de interior. Tamaño real parecido y distancias muy separadas:
# la escala en cuadro la da la profundidad.
CUPULAS = [
    dict(nombre="a", c=(3.5, 6.5, -0.9), R=1.9, tipo="pabellon", semilla=11),
    dict(nombre="b", c=(-0.6, 17.0, 1.2), R=1.7, tipo="torres", semilla=23),
    dict(nombre="c", c=(-7.0, 34.0, 6.5), R=1.8, tipo="terrazas", semilla=37),
]
# cintas: puntos de control, ancho, vueltas de torsión, fuerza, colores, semilla
CINTAS = [
    dict(P=[(-34, 36, -9), (-15, 27, -2.5), (-2, 23, 3), (11, 25, 6.5), (30, 33, 13)], ancho=5.5, torsion=0.9,
         fuerza=0.40, col=(AZUL, VIOLETA), semilla=1),
    dict(P=[(-26, 19, 8.5), (-11, 15, 5.2), (0, 17, 4.4), (12, 14, 7), (26, 18, 12)], ancho=3.6, torsion=0.6,
         fuerza=0.95, col=(VIOLETA, LILA), semilla=2),
    dict(P=[(-22, 12, -5.5), (-7, 10, -3.6), (6, 12, -3.2), (19, 9, -5.5)], ancho=1.7, torsion=1.3,
         fuerza=0.7, col=(AZUL, (0.10, 0.45, 1.0)), semilla=3),
    dict(P=[(9, 42, -16), (13, 39, -1), (9, 37, 12), (15, 41, 26)], ancho=7.0, torsion=0.5,
         fuerza=0.28, col=(VIOLETA, AZUL), semilla=4),
    dict(P=[(-30, 44, 20), (-12, 40, 13), (4, 43, 15), (24, 40, 22)], ancho=6.0, torsion=0.7,
         fuerza=0.30, col=(AZUL, VIOLETA), semilla=5),
]


# ------------------------------------------------------------------ el ave (punto de cambio)

def ave(estado="reposo", material="optico", modelo="unificado"):
    """ÚNICO punto de cambio del ave. Contrato: devuelve (raíz, eje).
    raíz: objeto vacío con el ave colgando; mira a +X, arriba +Z, unidad ≈ longitud total.
    eje(t): punto (x, z) de la línea central, t=0 rabadilla … 1 base del pico (0,9 ≈ cabeza).
    modelo «unificado»: el de ES-0036, cargado por su llamada desde /work/criaturas/b/unificado (solo
    lectura; si criatura-b lo pule, basta repetir el render). modelo «doble»: el de ES-0032."""
    if modelo == "unificado":
        import sys
        if "/work/criaturas/b/unificado" not in sys.path:
            sys.path.insert(0, "/work/criaturas/b/unificado")
        import colibri
        est = {"desplazamiento": "vuelo"}.get(estado, estado)
        raiz, cuenta = colibri.construir(estado=est, material=material)
        if est == "vuelo":
            colibri.desenfoque()        # las alas son objetos animados: desenfoque de movimiento real
        p = colibri.parametros(est)
        cu = getattr(colibri, "Cuerpo", cc.Cuerpo)(p)
    else:
        p = ca.pose(ca.BASE[1](), estado)
        raiz, cuenta = cc.construir(p, ca.mats_natural(material), "ave")
        cu = cc.Cuerpo(p)
    print("AVE", modelo, estado, cuenta)
    return raiz, (lambda t: tuple(float(x) for x in cu.c(t)[0]))


# ------------------------------------------------------------------ nodos y materiales de luz

def nodo(nt, tipo, ent=None, **prop):
    n = nt.nodes.new(tipo)
    for k, v in prop.items():
        setattr(n, k, v)
    for k, v in (ent or {}).items():
        s = n.inputs[k]
        if isinstance(v, bpy.types.NodeSocket):
            nt.links.new(v, s)
        else:
            s.default_value = v
    return n


def _mat(nt, op, a, b=None):
    ent = {0: a}
    if b is not None:
        ent[1] = b
    return nodo(nt, "ShaderNodeMath", ent, operation=op).outputs[0]


def _niebla(nt, largo):
    cd = nodo(nt, "ShaderNodeCameraData")
    return _mat(nt, "EXPONENT", _mat(nt, "MULTIPLY", cd.outputs["View Distance"], -1.0 / largo))


def _salida_luz(nt, out, color, fuerza, aditivo):
    em = nodo(nt, "ShaderNodeEmission", {"Strength": fuerza})
    if isinstance(color, bpy.types.NodeSocket):
        nt.links.new(color, em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = (*color, 1)
    if aditivo:
        tr = nodo(nt, "ShaderNodeBsdfTransparent")
        ad = nodo(nt, "ShaderNodeAddShader", {0: tr.outputs[0], 1: em.outputs[0]})
        nt.links.new(ad.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])


def mat_luz(nombre, color, fuerza, niebla=NIEBLA, aditivo=False):
    """Emisión uniforme atenuada con la distancia."""
    m, nt, out = cc._nuevo(nombre)
    _salida_luz(nt, out, color, _mat(nt, "MULTIPLY", _niebla(nt, niebla), fuerza), aditivo)
    return m


def mat_halo(nombre, color, fuerza, p=3.0, niebla=NIEBLA, rasante=False):
    """Esfera aditiva que solo brilla de frente: un resplandor blando desde cualquier ángulo.
    rasante=True la invierte: brilla solo en el contorno (el filo de una burbuja de cristal)."""
    m, nt, out = cc._nuevo(nombre)
    lw = nodo(nt, "ShaderNodeLayerWeight", {"Blend": 0.5})
    f = lw.outputs["Facing"] if rasante else _mat(nt, "SUBTRACT", 1.0, lw.outputs["Facing"])
    f = _mat(nt, "POWER", f, p)
    _salida_luz(nt, out, color, _mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", f, _niebla(nt, niebla)), fuerza), True)
    return m


def mat_cinta(nombre, c1, c2, fuerza, semilla=0.0, borde=1.4, niebla=NIEBLA):
    """Cinta de luz: se apaga hacia los bordes y los extremos, con hebras a lo largo."""
    m, nt, out = cc._nuevo(nombre)
    tc = nodo(nt, "ShaderNodeTexCoord")
    sep = nodo(nt, "ShaderNodeSeparateXYZ", {0: tc.outputs["UV"]})
    u, v = sep.outputs[0], sep.outputs[1]
    vec = nodo(nt, "ShaderNodeCombineXYZ", {0: _mat(nt, "MULTIPLY", u, 2.2), 1: _mat(nt, "MULTIPLY", v, 16.0),
                                            2: semilla * 7.3})
    noi = nodo(nt, "ShaderNodeTexNoise", {"Vector": vec.outputs[0], "Scale": 1.0, "Detail": 3.0})
    heb = nodo(nt, "ShaderNodeMapRange", {"Value": noi.outputs[0], "From Min": 0.40, "From Max": 0.72})
    heb = _mat(nt, "POWER", heb.outputs[0], 1.7)
    tr = _mat(nt, "POWER", _mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", v, _mat(nt, "SUBTRACT", 1.0, v)), 4.0), borde)
    lo = _mat(nt, "POWER", _mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", u, _mat(nt, "SUBTRACT", 1.0, u)), 4.0), 0.6)
    vec2 = nodo(nt, "ShaderNodeCombineXYZ", {0: _mat(nt, "MULTIPLY", u, 2.6), 1: semilla * 3.1 + 10.0})
    noi2 = nodo(nt, "ShaderNodeTexNoise", {"Vector": vec2.outputs[0], "Scale": 1.0, "Detail": 1.0})
    rampa = nodo(nt, "ShaderNodeValToRGB", {0: noi2.outputs[0]})
    e = rampa.color_ramp.elements
    e[0].position, e[0].color = 0.38, (*c1, 1)
    e[1].position, e[1].color = 0.62, (*c2, 1)
    f = _mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", tr, lo), _mat(nt, "ADD", heb, 0.16))
    f = _mat(nt, "MULTIPLY", _mat(nt, "MULTIPLY", f, _niebla(nt, niebla)), fuerza)
    _salida_luz(nt, out, rampa.outputs[0], f, True)
    return m


def _fuera_de_luz(ob):
    """La emisión se ve y se refleja, pero no ilumina ni proyecta sombra (sin ruido añadido)."""
    ob.visible_diffuse = False
    ob.visible_shadow = False
    return ob


def _obj(nombre, V, F, mat, liso=False, padre=None):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    if liso:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    me.materials.append(mat)
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    if padre is not None:
        ob.parent = padre
    return ob


# ------------------------------------------------------------------ geometría

def curva(P, n):
    """Catmull-Rom por los puntos de control."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    t = np.linspace(0, len(P) - 1, n)
    i = np.minimum(t.astype(int), len(P) - 2)
    f = (t - i)[:, None]
    p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2
                  + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)


def cinta(d, nu=260, nv=10):
    C = curva(d["P"], nu)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    B = np.cross(T, np.array([0.0, 0.3, 1.0]))
    B /= np.linalg.norm(B, axis=1)[:, None]
    N = np.cross(B, T)
    s = np.linspace(0, 1, nu)
    a = (d["torsion"] * 2 * np.pi * s + d["semilla"])[:, None]
    W = np.cos(a) * N + np.sin(a) * B
    ancho = d["ancho"] * (0.75 + 0.35 * np.sin(5.0 * s + d["semilla"] * 2.0))[:, None]
    vv = np.linspace(0, 1, nv)
    V = (C[:, None, :] + W[:, None, :] * ancho[:, None, :] * (vv[None, :, None] - 0.5)).reshape(-1, 3)
    F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1)
         for i in range(nu - 1) for j in range(nv - 1)]
    c1, c2 = d["col"]
    ob = _obj(f"cinta-{d['semilla']}", V, F, mat_cinta(f"cinta-{d['semilla']}", c1, c2, d["fuerza"], d["semilla"]),
              liso=True)
    me = ob.data
    idx = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", idx)
    uv = np.stack([np.repeat(s, nv), np.tile(vv, nu)], -1)[idx]
    me.uv_layers.new(name="uv").data.foreach_set("uv", uv.ravel())
    return _fuera_de_luz(ob)


def filamento(pts, grosor, mat, ciclico=False, padre=None):
    cu = bpy.data.curves.new("filamento", "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (float(p[0]), float(p[1]), float(p[2]), 1.0)
    sp.use_cyclic_u = ciclico
    cu.bevel_depth = grosor
    cu.bevel_resolution = 2
    cu.materials.append(mat)
    ob = bpy.data.objects.new("filamento", cu)
    bpy.context.scene.collection.objects.link(ob)
    if padre is not None:
        ob.parent = padre
    return _fuera_de_luz(ob)


def puntos(nombre, P, r, mat):
    """Muchos octaedros diminutos en una sola malla: destellos y estrellas."""
    o = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    f = np.array([(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)])
    P, r = np.asarray(P, float), np.asarray(r, float)
    V = (P[:, None, :] + o[None] * r[:, None, None]).reshape(-1, 3)
    F = (f[None] + 6 * np.arange(len(P))[:, None, None]).reshape(-1, 3)
    return _fuera_de_luz(_obj(nombre, V, F, mat))


def prisma(cx, cy, z0, r0, r1, h, lados=24, giro=0.0, sx=1.0, sy=1.0):
    """Prisma o tronco de cono (r1 arriba). Con lados=4 y sx, sy es una caja."""
    a = giro + np.arange(lados) * 2 * np.pi / lados
    k = 1 / math.cos(math.pi / lados) if lados == 4 else 1.0
    ring = np.stack([np.cos(a) * k, np.sin(a) * k], -1)
    if lados == 4:
        ring = np.array([(1, 1), (-1, 1), (-1, -1), (1, -1)], float)
        cg, sg = math.cos(giro), math.sin(giro)
        ring = ring * np.array([sx, sy])
        ring = np.stack([ring[:, 0] * cg - ring[:, 1] * sg, ring[:, 0] * sg + ring[:, 1] * cg], -1)
    V = [(cx + x * r0, cy + y * r0, z0) for x, y in ring] + [(cx + x * r1, cy + y * r1, z0 + h) for x, y in ring]
    n = lados
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range(n, 2 * n))]
    return np.array(V), F


class Malla:
    def __init__(self):
        self.V, self.F, self.n = [], [], 0

    def add(self, VF):
        V, F = VF
        self.V.append(V)
        self.F += [tuple(i + self.n for i in f) for f in F]
        self.n += len(V)

    def objeto(self, nombre, mat, padre):
        return _obj(nombre, np.vstack(self.V), self.F, mat, padre=padre)


def casquete(R, corte, grosor=0.018, n_lat=44, n_lon=80):
    """Cáscara esférica cortada en z = -corte·R, con cara exterior e interior."""
    ph = np.linspace(1e-3, math.acos(-corte), n_lat + 1)
    la = np.arange(n_lon) * 2 * np.pi / n_lon
    V, F = [], []
    for k, r in enumerate((R, R * (1 - grosor))):
        b = len(V)
        V += [(r * math.sin(a) * math.cos(l), r * math.sin(a) * math.sin(l), r * math.cos(a)) for a in ph for l in la]
        for i in range(n_lat):
            for j in range(n_lon):
                q = (b + i * n_lon + j, b + (i + 1) * n_lon + j, b + (i + 1) * n_lon + (j + 1) % n_lon,
                     b + i * n_lon + (j + 1) % n_lon)
                F.append(q if k == 0 else q[::-1])
    n0, n1 = n_lat * n_lon, (n_lat + 1) * n_lon + n_lat * n_lon
    F += [(n0 + j, n1 + j, n1 + (j + 1) % n_lon, n0 + (j + 1) % n_lon) for j in range(n_lon)]
    return V, F


# ------------------------------------------------------------------ cúpulas

def velar(m, largo=VELO, color=BRUMA):
    """Atmósfera sobre una superficie iluminada: de cara a cámara se funde con la bruma según la distancia.
    Aplicado al cristal y a la base de una cúpula, vela la cúpula entera (lo de dentro se ve a través)."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    src = out.inputs["Surface"].links[0].from_socket
    lp = nodo(nt, "ShaderNodeLightPath")
    f = _mat(nt, "MULTIPLY", _mat(nt, "SUBTRACT", 1.0, _niebla(nt, largo)), lp.outputs["Is Camera Ray"])
    em = nodo(nt, "ShaderNodeEmission", {"Color": (*color, 1), "Strength": 1.0})
    mx = nodo(nt, "ShaderNodeMixShader", {0: f, 1: src, 2: em.outputs[0]})
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def _interior(tipo, R, zf, rf, rng):
    """Arquitectura dentro de la cúpula, en coordenadas locales: volúmenes limpios y oscuros (planos,
    pórticos, terrazas) y la luz ámbar que sale de dentro por rendijas. Devuelve (muros, luz, vegetación)."""
    mu, lz, ve = Malla(), Malla(), Malla()

    def tope(rho):     # altura libre sobre el suelo a distancia rho del eje
        return math.sqrt(max((0.90 * R) ** 2 - rho ** 2, 0.0)) - zf

    def caja(x, y, z0, sx, sy, h, g=0.0):
        return prisma(x, y, z0, 1, 1, h, 4, g, sx, sy)

    if tipo == "torres":       # cinco láminas esbeltas; una rendija vertical de luz por cara
        g = 0.3
        mu.add(prisma(0, 0, zf, rf * 0.62, rf * 0.62, 0.025 * R, 48))
        for k in range(5):
            a, rho = 2.4 * k + rng.uniform(-0.3, 0.3), rf * (0.10 + 0.11 * k)
            s = R * (0.085 - 0.008 * k)
            h = min(R * (1.45 - 0.22 * k), tope(rho + 1.5 * s))
            x, y = rho * math.cos(a), rho * math.sin(a)
            mu.add(caja(x, y, zf, s, s, h, g))
            lz.add(caja(x, y, zf + 0.08 * h, s * 1.012, s * 0.09, 0.86 * h, g))
            lz.add(caja(x, y, zf + 0.08 * h, s * 0.09, s * 1.012, 0.86 * h, g))
    elif tipo == "pabellon":   # tres losas en voladizo; bajo cada una, muro ciego y una banda de luz
        g = 0.5
        cg, sg = math.cos(g), math.sin(g)

        def rot(x, y):
            return x * cg - y * sg, x * sg + y * cg

        mu.add(caja(0, 0, zf, rf * 0.74, rf * 0.42, 0.03 * R, g))
        z = zf + 0.03 * R
        for i in range(3):
            L, W = rf * (0.60 - 0.09 * i), rf * (0.30 - 0.04 * i)
            ox, oy = rot(rf * 0.12 * (1 if i % 2 else -1) - 0.08 * rf, 0.06 * rf)
            mu.add(caja(ox, oy, z, L * 0.80, W * 0.70, 0.11 * R, g))
            lz.add(caja(ox, oy, z + 0.11 * R, L * 0.78, W * 0.68, 0.035 * R, g))
            mu.add(caja(ox, oy, z + 0.145 * R, L, W, 0.03 * R, g))
            z += 0.175 * R
        for k in range(6):     # pórtico delante: seis marcos finos sobre una línea de luz en el suelo
            x = (-0.5 + k / 5) * 1.1 * rf * 0.60
            for yy in (-0.50 * rf, -0.36 * rf):
                mu.add(prisma(*rot(x, yy), zf + 0.03 * R, 0.010 * R, 0.010 * R, 0.20 * R, 8))
            mu.add(caja(*rot(x, -0.43 * rf), zf + 0.23 * R, 0.012 * R, 0.085 * rf, 0.015 * R, g))
        lz.add(caja(*rot(0, -0.43 * rf), zf + 0.03 * R, rf * 0.36, 0.012 * rf, 0.006 * R, g))
        x, y = rot(0.56 * rf, 0.10 * rf)   # lámina alta con una sola rendija
        h = tope(0.70 * rf)
        mu.add(caja(x, y, zf, 0.022 * R, 0.13 * R, h, g))
        lz.add(caja(x, y, zf + 0.12 * h, 0.024 * R, 0.014 * R, 0.76 * h, g))
    else:                      # terrazas: discos escalonados; entre disco y disco, un anillo de luz
        z = zf
        for r in (0.66, 0.50, 0.34, 0.20):
            mu.add(prisma(0, 0, z, rf * r * 0.86, rf * r * 0.86, 0.10 * R, 48))
            lz.add(prisma(0, 0, z + 0.10 * R, rf * r * 0.84, rf * r * 0.84, 0.03 * R, 48))
            mu.add(prisma(0, 0, z + 0.13 * R, rf * r, rf * r, 0.025 * R, 48))
            z += 0.155 * R
        mu.add(prisma(0, 0, z, 0.012 * R, 0.004 * R, min(0.40 * R, 0.88 * R - z), 8))
    for _ in range(4):         # unos pocos cipreses en el borde
        a, rho = rng.uniform(0, 2 * np.pi), rf * rng.uniform(0.72, 0.86)
        h = R * rng.uniform(0.14, 0.24)
        ve.add(prisma(rho * math.cos(a), rho * math.sin(a), zf, h * 0.18, 0.0, min(h, tope(rho) * 0.9), 10))
    return mu, lz, ve


def cupula(d, corte=0.42):
    R, c = d["R"], d["c"]
    rng = np.random.default_rng(d["semilla"])
    zf, rf = -corte * R, R * math.sqrt(1 - corte ** 2)
    raiz = bpy.data.objects.new(f"cupula-{d['nombre']}", None)
    raiz.location = c
    bpy.context.scene.collection.objects.link(raiz)
    vidrio = cc.mat_simple("vidrio", **{"Base Color": (0.90, 0.95, 1.0, 1), "Roughness": 0.015, "IOR": 1.45,
                                        "Transmission Weight": 1.0})
    V, F = casquete(R, corte)
    _obj("vidrio", V, F, velar(vidrio), liso=True, padre=raiz)
    # filo frío del cristal: sin entorno que reflejar, la burbuja no se leería
    V2, F2 = casquete(R * 1.004, corte * 0.996, grosor=0.001)
    _fuera_de_luz(_obj("filo", V2, F2, mat_halo("filo-vidrio", (0.35, 0.55, 1.0), 0.40, p=7.0, rasante=True),
                       liso=True, padre=raiz))
    metal = cc.mat_simple("base", **{"Base Color": (0.020, 0.024, 0.045, 1), "Metallic": 0.9, "Roughness": 0.32})
    b = Malla()
    b.add(prisma(0, 0, zf - 0.07 * R, rf * 1.07, rf * 1.07, 0.07 * R, 64))
    b.add(prisma(0, 0, zf - 0.07 * R - 0.34 * R, rf * 0.10, rf * 1.0, 0.34 * R, 64))
    b.objeto("base", velar(metal), raiz)
    suelo = cc.mat_simple("suelo", **{"Base Color": (0.10, 0.065, 0.040, 1), "Roughness": 0.6})
    s = Malla()
    s.add(prisma(0, 0, zf - 0.005 * R, rf * 0.985, rf * 0.985, 0.012 * R, 64))
    s.objeto("suelo", suelo, raiz)
    mu, lz, ve = _interior(d["tipo"], R, zf, rf, rng)
    mu.objeto("muros", cc.mat_simple("muro", **{"Base Color": (0.085, 0.060, 0.045, 1), "Roughness": 0.5}), raiz)
    luz = cc.mat_simple("luz-interior", **{"Base Color": (0, 0, 0, 1), "Emission Color": (1.0, 0.36, 0.06, 1),
                                           "Emission Strength": 4.0})
    lz.objeto("luz", luz, raiz)
    ve.objeto("verde", cc.mat_simple("verde", **{"Base Color": (0.030, 0.060, 0.028, 1), "Roughness": 0.8}), raiz)
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    filamento(np.stack([rf * 1.075 * np.cos(a), rf * 1.075 * np.sin(a), np.full_like(a, zf - 0.02 * R)], -1),
              0.010 * R, mat_luz("aro", CALIDO, 5.0), ciclico=True, padre=raiz)
    for k, (x, y, z, w) in enumerate([(0.62, 0.38, 0.16, 1.7), (-0.55, -0.50, 0.16, 1.5), (0.0, 0.0, 1.15, 0.5)]):
        ld = bpy.data.lights.new("interior", "POINT")
        ld.energy = w * R * R
        ld.color = AMBAR if k < 2 else CALIDO
        ld.shadow_soft_size = 0.05 * R
        lo = bpy.data.objects.new("interior", ld)
        lo.location = (x * rf, y * rf, zf + z * R * 0.58)
        lo.visible_transmission = False     # si no, la lámpara se ve como una mancha blanca tras el cristal
        lo.visible_glossy = False
        lo.parent = raiz
        bpy.context.scene.collection.objects.link(lo)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=R * 1.75, location=(0, 0, 0))
    h = bpy.context.object
    h.data.polygons.foreach_set("use_smooth", [True] * len(h.data.polygons))
    h.data.materials.append(mat_halo("halo-cupula", AMBAR, 0.035, p=3.5))
    h.parent = raiz
    _fuera_de_luz(h)
    d["ancla"] = np.array(c) + np.array([0, 0, zf - 0.41 * R])
    return raiz


# ------------------------------------------------------------------ la escena completa

def construir(semilla=7, cintas=None, hebras=1, libres=2, sueltos=8, estrellas=50):
    """La escena. cintas: {índice de CINTAS: factor de fuerza}; None las pone todas (recargado: mejor una
    dominante y una tenue). hebras: líneas por unión entre cúpulas. libres: filamentos sueltos."""
    rng = np.random.default_rng(semilla)
    for i, d in enumerate(CINTAS):
        if cintas is None or i in cintas:
            cinta(dict(d, fuerza=d["fuerza"] * (1.0 if cintas is None else cintas[i])))
    for d in CUPULAS:
        cupula(d)
    # filamentos entre cúpulas: haces de tres hebras con distinta comba
    hilo = mat_luz("hilo", (0.30, 0.48, 1.0), 2.4)
    fino = mat_luz("hilo-fino", (0.36, 0.30, 1.0), 1.0)
    perlas, s = [], np.linspace(0, 1, 90)[:, None]
    for i, j in ((0, 1), (1, 2), (0, 2)):
        a, b = CUPULAS[i]["ancla"], CUPULAS[j]["ancla"]
        L = np.linalg.norm(b - a)
        for k in range(hebras):
            lat = np.array([rng.uniform(-1, 1), rng.uniform(-0.3, 0.3), 0]) * 0.05 * L
            P = a + (b - a) * s + (np.array([0, 0, -1.0]) * (0.05 + 0.04 * k) * L + lat) * np.sin(np.pi * s)
            filamento(P, 0.007 if k == 0 else 0.004, hilo if k == 0 else fino)
            if k == 0:
                perlas += [P[int(q)] for q in rng.uniform(8, 82, 3)]
    # filamentos libres que cruzan el espacio
    for _ in range(libres):
        o = np.array([rng.uniform(-18, 18), rng.uniform(4, 34), rng.uniform(-7, 9)])
        dvec = np.array([rng.uniform(-1, 1), rng.uniform(-0.5, 0.5), rng.uniform(-0.25, 0.25)])
        dvec = dvec / np.linalg.norm(dvec) * rng.uniform(10, 26)
        C = [o - dvec / 2, o - dvec / 6 + rng.normal(0, 1.2, 3), o + dvec / 6 + rng.normal(0, 1.2, 3), o + dvec / 2]
        P = curva(C, 80)
        filamento(P, rng.uniform(0.003, 0.006), fino)
        perlas += [P[int(q)] for q in rng.uniform(5, 75, 2)]
    # destellos cálidos: sobre los filamentos y sueltos
    P = np.array(perlas + [(rng.uniform(-15, 15), rng.uniform(2.5, 32), rng.uniform(-6, 8)) for _ in range(sueltos)])
    puntos("destellos", P, rng.uniform(0.008, 0.020, len(P)) * (1 + P[:, 1] / 22),
           mat_luz("destello", (1.0, 0.42, 0.10), 22.0))
    # estrellas frías, lejos
    n = estrellas
    E = np.stack([rng.uniform(-70, 70, n), rng.uniform(45, 90, n), rng.uniform(-40, 45, n)], -1)
    puntos("estrellas", E, rng.uniform(0.012, 0.035, n), mat_luz("estrella", (0.55, 0.68, 1.0), 4.0, niebla=200))
    # masas de atmósfera: resplandores muy tenues detrás
    for c, r, col, f in [((-4, 34, 4), 17, AZUL, 0.020), ((14, 40, 10), 20, VIOLETA, 0.016),
                         ((-18, 30, -6), 13, VIOLETA, 0.012)]:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=c)
        h = bpy.context.object
        h.data.polygons.foreach_set("use_smooth", [True] * len(h.data.polygons))
        h.data.materials.append(mat_halo("atmosfera", col, f, p=2.5, niebla=400))
        _fuera_de_luz(h)


def plato(pos, objetivo):
    """Marco local del rodaje: el ave en su origen, la cámara en -Y mirando a +Y, que apunta a «objetivo»."""
    e = bpy.data.objects.new("plato", None)
    e.location = pos
    d = Vector(objetivo) - Vector(pos)
    e.rotation_euler = (math.atan2(d.z, math.hypot(d.x, d.y)), 0.0, math.atan2(-d.x, d.y))
    bpy.context.scene.collection.objects.link(e)
    return e


# ------------------------------------------------------------------ acabado (resplandor y viñeta)

def _desenfoque(a, sigma):
    h, w = a.shape[:2]
    m = int(sigma * 3)
    b = np.pad(a, ((m, m), (m, m), (0, 0)), mode="edge")
    fy = np.fft.fftfreq(b.shape[0])[:, None]
    fx = np.fft.rfftfreq(b.shape[1])[None, :]
    k = np.exp(-2 * (np.pi * sigma) ** 2 * (fx ** 2 + fy ** 2))
    out = np.stack([np.fft.irfft2(np.fft.rfft2(b[..., c]) * k, s=b.shape[:2]) for c in range(3)], -1)
    return out[m:m + h, m:m + w]


def acabado(crudo, final, brillo=0.55, vineta=0.30):
    a = cc.leer(crudo)[..., :3].astype(np.float64)
    h, w = a.shape[:2]
    luz = np.clip((a - 0.50) / 0.50, 0, 1) ** 1.5
    g = 0.6 * _desenfoque(luz, w / 160) + 0.5 * _desenfoque(luz, w / 40)
    a = 1 - (1 - a) * (1 - np.clip(g * brillo, 0, 1))
    y, x = np.mgrid[0:h, 0:w]
    r2 = ((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2
    a *= (1 - vineta * np.clip(r2 / 2, 0, 1) ** 1.3)[..., None]
    cc.guardar(a, final)
