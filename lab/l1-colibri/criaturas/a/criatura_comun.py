"""ES-0032 · diseñador de criatura «a» · módulo común (/work/criaturas/a/).

Escultura de CONCEPTO por script: se construye para ser fotografiada, no es malla de producción
(sin UV, sin presupuesto de triángulos, sin rig). Parte del animal, no del isotipo ni de V1/V2.

Convención: el ave mira a +X, arriba +Z, ala izquierda en +Y. Unidad ≈ longitud total del ave.
Piezas: cuerpo (superficie por secciones sobre una línea central articulada), pico, ojos,
plumaje de contorno (una pieza con grosor por pluma, en filas solapadas), gorguera/corona
(escamas), ala (10 primarias, 6 secundarias, coberteras en capas, por arriba y por abajo) y
cola (10 rectrices). Cada pluma es una lámina lenticular: dos caras, comba, curvatura y raquis.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

BASE = "/work/criaturas/a"
SAL = BASE + "/salida"
TMP = BASE + "/tmp"
rad = math.radians


def lerp(a, b, f):
    return a + (b - a) * f


def spline(tk, yk, t):
    """Hermite cúbico (tangentes de Catmull-Rom) con nudos no uniformes. yk (K,) o (K,D)."""
    tk = np.asarray(tk, float)
    yk = np.asarray(yk, float)
    uno = yk.ndim == 1
    if uno:
        yk = yk[:, None]
    t = np.atleast_1d(np.asarray(t, float))
    m = np.empty_like(yk)
    m[1:-1] = (yk[2:] - yk[:-2]) / (tk[2:] - tk[:-2])[:, None]
    m[0] = (yk[1] - yk[0]) / (tk[1] - tk[0])
    m[-1] = (yk[-1] - yk[-2]) / (tk[-1] - tk[-2])
    i = np.clip(np.searchsorted(tk, t, side="right") - 1, 0, len(tk) - 2)
    h = (tk[i + 1] - tk[i])[:, None]
    s = ((t - tk[i]) / (tk[i + 1] - tk[i]))[:, None]
    r = ((2 * s ** 3 - 3 * s ** 2 + 1) * yk[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i]
         + (-2 * s ** 3 + 3 * s ** 2) * yk[i + 1] + (s ** 3 - s ** 2) * h * m[i + 1])
    return r[:, 0] if uno else r


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)


# ------------------------------------------------------------------ acumulador de piezas

class Acum:
    def __init__(self):
        self.v, self.f, self.c, self.c2, self.n = [], [], [], [], 0

    def add(self, V, F, u, rnd, zona, espejo=False, alfa=1.0):
        V = np.array(V, dtype=np.float64)
        F = np.asarray(F)
        if espejo:
            V[:, 1] *= -1
            F = F[:, ::-1]
        self.v.append(V)
        self.f.append(F + self.n)
        c = np.ones((len(V), 4), dtype=np.float32)
        u = np.asarray(u, dtype=np.float32)
        c2 = np.zeros((len(V), 4), dtype=np.float32)   # «pluma2»: R = v a través de la pluma (-1…1)
        if u.ndim == 2:
            c2[:, 0] = u[:, 1]
            u = u[:, 0]
        self.c2.append(c2)
        c[:, 0] = u
        c[:, 1] = rnd
        c[:, 2] = zona
        c[:, 3] = alfa
        self.c.append(c)
        self.n += len(V)

    def objeto(self, nombre, suave=True):
        if not self.v:
            return None
        V = np.vstack(self.v)
        F = np.vstack(self.f)
        C = np.vstack(self.c)
        me = bpy.data.meshes.new(nombre)
        me.from_pydata(V.tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", [suave] * len(me.polygons))
        at = me.color_attributes.new("pluma", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", C.ravel())
        at2 = me.color_attributes.new("pluma2", "FLOAT_COLOR", "POINT")
        at2.data.foreach_set("color", np.vstack(self.c2).ravel())
        me.update()
        ob = bpy.data.objects.new(nombre, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


_caras = {}


def _caras_pluma(nu, nv):
    k = (nu, nv)
    if k not in _caras:
        n1 = nv + 1
        N = (nu + 1) * n1
        f = []
        for i in range(nu):
            for j in range(nv):
                a, b, c, d = i * n1 + j, (i + 1) * n1 + j, (i + 1) * n1 + j + 1, i * n1 + j + 1
                f.append((a, b, c, d))
                f.append((N + d, N + c, N + b, N + a))
        _caras[k] = np.array(f, dtype=np.int64)
    return _caras[k]


def pluma(L, W, nu=6, nv=4, b=0.3, pp=3.0, q=0.5, comba=0.3, curva=0.2, hoz=0.0, grosor=0.1,
          asim=0.0, onda=0.0, wmin=0.05, raquis=0.0, giro=0.0):
    """Lámina lenticular. Local: x a lo largo, y hacia el borde de ataque, z cara superior.
    b: dónde alcanza el ancho pleno; pp,q: forma de la punta; comba: transversal; curva: la punta
    baja; hoz: curva en el plano; asim: vexilo de ataque más estrecho; raquis: cresta central."""
    s = np.linspace(0, 1, nu + 1)
    u = np.sin(s * np.pi / 2) if nu <= 8 else 1 - (1 - s) ** 1.35
    v = np.linspace(-1, 1, nv + 1)
    U, V = np.meshgrid(u, v, indexing="ij")
    w = np.clip(U / b, 0, 1) ** 0.7 * np.clip(1 - U ** pp, 0, 1) ** q
    w = np.maximum(w, wmin)
    lado = np.where(V > 0, 1 - asim, 1 + asim)
    x = U * L
    ey = hoz * L * U ** 2                                      # eje (raquis)
    ez = -curva * L * U ** 2 + onda * L * np.sin(2 * np.pi * U) * U
    dy = 0.5 * W * w * V * lado                                 # sección
    dz = -comba * W * w * V ** 2 * 0.5
    h = (grosor * W * np.sqrt(np.clip(1 - V ** 2, 0, 1)) * (1 - 0.6 * U)
         * np.clip((1 - U) * 6, 0, 1) * np.clip(U * 8 + 0.3, 0, 1))
    cresta = raquis * W * np.exp(-(V / 0.18) ** 2) * (1 - 0.8 * U)
    cg, sg = np.cos(giro * U), np.sin(giro * U)

    def cara(dzz):
        return np.stack([x, ey + dy * cg - dzz * sg, ez + dy * sg + dzz * cg], -1).reshape(-1, 3)

    top = cara(dz + h + cresta)
    bot = cara(dz - 0.35 * h)
    uu = np.stack([np.concatenate([U.ravel(), U.ravel()]), np.concatenate([V.ravel(), V.ravel()])], -1)
    return np.vstack([top, bot]), _caras_pluma(nu, nv), uu


def coloca(v, O, X, Y, Z):
    return O + v[:, 0:1] * X + v[:, 1:2] * Y + v[:, 2:3] * Z


# ------------------------------------------------------------------ cuerpo

class Cuerpo:
    TK = np.array([0.0, 0.30, 0.58, 0.74, 0.90, 1.0])

    def __init__(self, p):
        self.p = p
        L = [0.13, 0.12, 0.055 * p["cuello"], 0.055, 0.065]
        A = [p["cabeceo"] - 10, p["cabeceo"], p["ang_cuello"], p["ang_cabeza"], p["ang_pico"]]
        pts = [(0.0, 0.0)]
        for l, a in zip(L, A):
            pts.append((pts[-1][0] + l * math.cos(rad(a)), pts[-1][1] + l * math.sin(rad(a))))
        self.J = np.array(pts)
        self.J = self.J - spline(self.TK, self.J, 0.45)[0]
        tab = np.array(p["perfil"], float)
        self.tt, self.tr = tab[:, 0], tab[:, 1:4]

    def c(self, t):
        return spline(self.TK, self.J, t)

    def marco(self, t):
        t = np.atleast_1d(np.asarray(t, float))
        T = unit(self.c(t + 1e-3) - self.c(t - 1e-3))
        U = np.stack([-T[:, 1], T[:, 0]], -1)
        return self.c(t), T, U

    def radios(self, t):
        return spline(self.tt, self.tr, t)

    def punto(self, t, th, infla=0.0):
        t = np.atleast_1d(np.asarray(t, float))
        th = np.atleast_1d(np.asarray(th, float))
        t, th = np.broadcast_arrays(t, th)
        c, T, U = self.marco(t)
        r = self.radios(t) + infla
        qk = self.p["quilla"] * np.exp(-((t - 0.45) / 0.13) ** 2)
        sn, cs = np.sin(th), np.cos(th)
        el = np.where(cs < 0, 1 + qk, 1.0)
        lat = r[:, 0] * np.sign(sn) * np.abs(sn) ** el
        ver = np.where(cs >= 0, r[:, 1], r[:, 2]) * cs
        return np.stack([c[:, 0] + U[:, 0] * ver, lat, c[:, 1] + U[:, 1] * ver], -1)

    def malla(self, nt=80, nth=40):
        ts = np.linspace(0, 1, nt)
        ths = np.linspace(0, 2 * np.pi, nth, endpoint=False)
        Tg, Hg = np.meshgrid(ts, ths, indexing="ij")
        V = self.punto(Tg.ravel(), Hg.ravel())
        F = []
        for i in range(nt - 1):
            for j in range(nth):
                a, b = i * nth + j, i * nth + (j + 1) % nth
                # normal hacia fuera: dP/dt × dP/dth
                F.append((a, a + nth, b + nth, b))
        tapas = [list(range(nth))[::-1], [(nt - 1) * nth + j for j in range(nth)]]
        me = bpy.data.meshes.new("cuerpo")
        me.from_pydata(V.tolist(), [], [list(f) for f in F] + tapas)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.update()
        ob = bpy.data.objects.new("cuerpo", me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


def _tubo(estaciones, ry, rz, lados=10, ejes=None):
    """Tubo por estaciones (K,3) con radios (K,) en dos ejes (K,3) dados o deducidos."""
    P = np.asarray(estaciones, float)
    K = len(P)
    T = unit(np.gradient(P, axis=0))
    if ejes is None:
        ref = np.array([0.0, 1.0, 0.0])
        A = unit(np.cross(T, ref))
        B = np.cross(T, A)
    else:
        A, B = ejes
    an = np.linspace(0, 2 * np.pi, lados, endpoint=False)
    V = (P[:, None, :] + np.cos(an)[None, :, None] * np.asarray(ry)[:, None, None] * B[:, None, :]
         + np.sin(an)[None, :, None] * np.asarray(rz)[:, None, None] * A[:, None, :]).reshape(-1, 3)
    F = []
    for i in range(K - 1):
        for j in range(lados):
            a, b = i * lados + j, i * lados + (j + 1) % lados
            F.append((a, b, b + lados, a + lados))
    return V, np.array(F, dtype=np.int64)


def pico(cu, p, A):
    L = p["pico_L"]
    a = rad(p["ang_pico"])
    d = np.array([math.cos(a), 0, math.sin(a)])
    n = np.array([-math.sin(a), 0, math.cos(a)])
    c1 = cu.c(1.0)[0]
    base = np.array([c1[0], 0, c1[1]]) - d * 0.012
    u = np.linspace(0, 1, 18)
    P = base[None] + d[None] * (u[:, None] * (L + 0.012)) - n[None] * (p["pico_dec"] * L * u[:, None] ** 2)
    r = p["pico_r"] * (1 - u) ** 0.8 + 0.0016
    V, F = _tubo(P, r * 1.0, r * 1.12, lados=12)
    A["pico"].add(V, F, np.repeat(u, 12), 0.5, 0.5)


def ojos(cu, p, A):
    r = p["ojo_r"]
    cen = []
    for s in (1, -1):
        P = cu.punto(p["ojo_t"], s * p["ojo_th"] * np.pi)[0]
        c, T, U = cu.marco(p["ojo_t"])
        eje = np.array([c[0, 0], 0, c[0, 1]])
        N = unit(P - eje)
        O = P - N * r * p.get("ojo_hundido", 0.45)
        cen.append(O)
        nu, nv = 10, 14
        ph = np.linspace(0, np.pi, nu + 1)
        la = np.linspace(0, 2 * np.pi, nv, endpoint=False)
        V = np.array([O + r * np.array([math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)])
                      for a in ph for b in la])
        F = []
        for i in range(nu):
            for j in range(nv):
                a_, b_ = i * nv + j, i * nv + (j + 1) % nv
                F.append((a_, a_ + nv, b_ + nv, b_))
        A["ojo"].add(V, np.array(F), 0.5, 0.5, 0.5)
        if p.get("cornea"):   # casquete transparente algo mayor: da el reflejo y la profundidad del ojo
            A["cornea"].add(O + (V - O) * 1.07 + N * r * 0.05, np.array(F), 0.5, 0.5, 0.5)
    return cen


def plumaje(cu, p, A, rng, ojos_c):
    """Plumas de contorno en filas solapadas, de la rabadilla a la frente; tractos por región."""
    t, fila, cuenta = 0.035, 0, {"contorno": 0, "gorguera": 0, "corona": 0}
    g, co = p.get("gorguera"), p.get("corona")
    dens = p.get("densidad", 1.0)
    while t < 0.994:
        tam = float(spline(p["tam_t"], p["tam_v"], t)[0]) / dens ** 0.5
        cc = cu.c(np.array([t + 1e-3, t - 1e-3]))
        dcdt = np.linalg.norm(cc[0] - cc[1]) / 2e-3
        r = cu.radios(t)[0]
        circ = 2 * np.pi * math.sqrt((r[0] ** 2 + ((r[1] + r[2]) / 2) ** 2) / 2)
        cp = p.get("contorno_p", {})
        W = cp.get("w", 0.86) * tam
        n = max(8, int(circ / (0.46 * W)))
        th = 2 * np.pi * (np.arange(n) + 0.5 * (fila % 2) + rng.uniform(-0.3, 0.3, n) + 0.37 * fila) / n
        P0 = cu.punto(t, th)
        Pt = cu.punto(t + 2e-3, th) - cu.punto(t - 2e-3, th)
        Ph = cu.punto(t, th + 1e-2) - cu.punto(t, th - 1e-2)
        N = unit(np.cross(Pt, Ph))
        D = -unit(Pt)
        D = unit(D - N * np.sum(D * N, -1, keepdims=True))
        thn = (th + np.pi) % (2 * np.pi) - np.pi
        for k in range(n):
            av, ad = np.pi - abs(thn[k]), abs(thn[k])
            if any(np.linalg.norm(P0[k] * np.array([1, s, 1]) - oc) < p["ojo_r"] * 1.05
                   for oc, s in zip(ojos_c, (1, 1))):
                continue
            tr = "contorno"
            if g and g[0] < t < g[1]:
                f = (g[1] - t) / (g[1] - g[0])
                if av < g[2] * np.pi * (0.45 + 0.55 * math.sin(np.pi * min(1.0, f * 0.85 + 0.12)) ** 0.5):
                    tr = "gorguera"
            if co and t > co[0] and ad < co[1] * np.pi * min(1.0, 0.5 + (1 - t) * 9):
                tr = "corona"
            rn = rng.random()
            zona = (1 - math.cos(thn[k])) / 2
            mo = p.get("mancha_ojo")   # mancha clara tras el ojo: (dt hacia atrás, radio)
            if mo and tr == "contorno" and any(
                    np.linalg.norm(P0[k] * np.array([1, s, 1]) - (oc + D[k] * mo[0])) < mo[1] for oc, s in
                    zip(ojos_c, (1, 1))):
                zona = 1.0
            if tr == "contorno":
                Lk = tam * (0.9 + 0.25 * rn)
                v, F, uu = pluma(Lk, W * (0.9 + 0.2 * rng.random()), nu=6, nv=cp.get("nv", 4), b=0.35,
                                 pp=cp.get("pp", 3), q=0.5, comba=cp.get("comba", 0.26), curva=0.20,
                                 grosor=cp.get("grosor", 0.10), raquis=0.0)
                incl = rad(cp.get("incl", 10) + cp.get("incl_var", 6) * rng.random())
                giro = rng.normal(0, 0.14)
            else:
                e = p["escama"]
                Lk = tam * e["L"]
                v, F, uu = pluma(Lk, Lk * e["W"], nu=6, nv=4, b=0.3, pp=5, q=0.5,
                                 comba=e["comba"], curva=0.04, grosor=e["grosor"])
                incl, giro = rad(e["incl"] + 4 * rng.random()), rng.normal(0, 0.04)
            Y0 = np.cross(N[k], D[k])
            Dk = unit(D[k] * math.cos(giro) + Y0 * math.sin(giro))
            X = Dk * math.cos(incl) + N[k] * math.sin(incl)
            Z = N[k] * math.cos(incl) - Dk * math.sin(incl)
            Y = np.cross(Z, X)
            O = P0[k] - X * 0.18 * Lk - N[k] * 0.02 * Lk
            A[tr].add(coloca(v, O, X, Y, Z), F, uu, rn, zona)
            cuenta[tr] += 1
        t += p.get("solape", 0.40) * tam / dcdt
        fila += 1
    return cuenta


# ------------------------------------------------------------------ ala

def _hueso(pts, s):
    """Punto a fracción s de la polilínea pts (K,2)."""
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    ac = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    return np.array([np.interp(s, ac, pts[:, 0]), np.interp(s, ac, pts[:, 1])])


def ala_local(p, est, rng):
    """Devuelve lista de (tracto, V, F, u, rnd, zona) en el marco local del ala DERECHA:
    x envergadura hacia la punta, y borde de ataque, z dorso."""
    k = p["ala_k"]
    f = est.get("pliegue", 0.0)
    hom = np.array([0.0, 0.0])
    # brazo muy corto y pegado al cuerpo, sin codo visible; casi toda la pala son primarias
    codo = lerp(np.array([0.022, -0.014]), np.array([0.004, -0.026]), f) * k
    mun = lerp(np.array([0.050, 0.008]), np.array([0.026, 0.008]), f) * k
    fin = lerp(np.array([0.200, 0.000]), np.array([0.042, -0.030]), f) * k
    hueso = np.array([hom, codo, mun, fin])
    out = []

    def pon(tr, a, alfa, z0, v, F, uu, rn, rodar=0.0, alza=0.0, abajo=False, zo=0.0):
        X = np.array([math.cos(alfa), -math.sin(alfa), 0.0])
        Y = np.array([math.sin(alfa), math.cos(alfa), 0.0])
        Z = np.array([0.0, 0.0, 1.0])
        if abajo:
            Y, Z = -Y, -Z
        if alza:
            X, Z = X * math.cos(alza) + Z * math.sin(alza), Z * math.cos(alza) - X * math.sin(alza)
        if rodar:
            Y, Z = Y * math.cos(rodar) + Z * math.sin(rodar), Z * math.cos(rodar) - Y * math.sin(rodar)
        O = np.array([a[0], a[1], z0])
        out.append((tr, coloca(v, O, X, Y, Z), F, uu, rn, zo))

    np_ = p.get("n_prim", 10)
    for i in range(np_):
        fr = i / (np_ - 1)
        a = lerp(mun, fin, fr)
        alfa = rad(lerp(lerp(p.get("prim_a0", 70), 5, fr ** p.get("prim_abanico", 0.68)),
                        lerp(71, 88, fr ** 0.7), f))
        L = lerp(0.150, 0.320, fr ** 0.9) * k * p.get("prim", 1.0)
        W = lerp(0.074, 0.046, fr) * k * p.get("prim_w", 1.0)
        v, F, uu = pluma(L, W, nu=14, nv=6, b=0.10, pp=p.get("prim_pp", 3.6), q=0.55, comba=0.16, curva=0.03,
                         hoz=-p.get("hoz", 0.10) * (0.35 + 0.65 * fr), grosor=0.11, asim=0.38 * fr,
                         raquis=0.07, wmin=0.08)
        pon("vuelo", a, alfa, 0.0009 * k * (np_ - 1 - i), v, F, uu, rng.random(), rodar=rad(7))
    for j in range(6):
        fr = j / 5
        a = lerp(mun * 0.92, np.array([0.014, -0.012]) * k, fr)
        alfa = rad(lerp(lerp(78, 90, fr), 86, f))
        v, F, uu = pluma(lerp(0.146, 0.116, fr) * k, 0.060 * k, nu=12, nv=6, b=0.12, pp=4, q=0.55, comba=0.25,
                         curva=0.05, hoz=-0.03, grosor=0.11, asim=0.15, raquis=0.07)
        pon("vuelo", a, alfa, 0.0009 * k * (np_ + j), v, F, uu, rng.random(), rodar=rad(6), zo=0.5)

    def fila(n, s0, s1, dy, L0, L1, Wr, a0, a1, z, abajo=False, tr="coberteras", b=0.35, alza=5):
        for i in range(n):
            fr = i / (n - 1)
            a = _hueso(hueso, lerp(s0, s1, fr)) + np.array([0, dy * k])
            alfa = rad(lerp(lerp(a0, a1, fr), 84, f) + rng.normal(0, 2.5))
            L = lerp(L0, L1, fr) * k * (0.92 + 0.16 * rng.random())
            v, F, uu = pluma(L, L * Wr, nu=6, nv=4, b=b, pp=3.5, q=0.5, comba=0.35, curva=0.10, grosor=0.13)
            pon(tr, a, alfa, z * k, v, F, uu, rng.random(), alza=rad(alza), abajo=abajo)

    fila(11, 0.50, 1.00, 0.000, 0.078, 0.050, 0.34, 72, 8, 0.0105)     # mayores de primarias
    fila(8, 0.06, 0.50, 0.000, 0.064, 0.070, 0.40, 88, 76, 0.0125)      # mayores de secundarias
    fila(17, 0.03, 0.99, 0.004, 0.040, 0.030, 0.55, 80, 18, 0.0140)     # medianas
    fila(22, 0.02, 0.99, 0.009, 0.026, 0.019, 0.70, 76, 22, 0.0150)     # menores
    # marginales: nacen en el borde de ataque, por arriba y por abajo, con base ancha (borde continuo)
    liso = p.get("borde_liso", False)   # borde de ataque como canto liso emplumado, sin fila marginal
    if f < 0.5 and not liso:   # plegada, el hueso se recoge y estas bases anchas asomarían como un volante
        fila(34, 0.00, 1.00, 0.0150, 0.030, 0.018, 0.80, 66, 26, 0.0050, b=0.04, alza=2)
        fila(34, 0.00, 1.00, 0.0150, 0.028, 0.017, 0.80, 66, 26, 0.0030, abajo=True, b=0.04, alza=2)
    fila(13, 0.05, 1.00, 0.000, 0.066, 0.046, 0.42, 84, 10, -0.0040, abajo=True)
    fila(17, 0.03, 0.99, 0.005, 0.036, 0.026, 0.60, 80, 20, -0.0065, abajo=True)
    fila(22, 0.02, 0.99, 0.011, 0.018, 0.013, 0.70, 74, 26, -0.0072, abajo=True)

    ss = np.linspace(0, 1, 20)
    P = np.array([np.append(_hueso(hueso, s) + np.array([0, 0.006 * k]), 0.004 * k) for s in ss])
    ejA = np.tile(np.array([0.0, 0.0, 1.0]), (20, 1))
    Tt = unit(np.gradient(P, axis=0))
    ejB = unit(np.cross(ejA, Tt))
    if liso:
        P[:, 1] += 0.0005 * k
        P[:, 2] += 0.0008 * k
        V, F = _tubo(P, lerp(0.0048, 0.0020, ss) * k, lerp(0.0044, 0.0018, ss) * k, lados=14, ejes=(ejA, ejB))
    else:
        V, F = _tubo(P, lerp(0.0075, 0.0028, ss) * k, lerp(0.0060, 0.0022, ss) * k, lados=10, ejes=(ejA, ejB))
    out.append(("coberteras", V, F, 0.6, 0.5, 0.0))

    # deformación del conjunto: arco de envergadura, comba de cuerda y torsión
    S = 0.5 * k * p.get("prim", 1.0)
    res = []
    for tr, V, F, uu, rn, zo in out:
        V = V.copy()
        rr = np.clip(V[:, 0] / S, 0, 1.3)
        V[:, 2] += est.get("arco", 0.0) * S * rr ** 2 - est.get("comba", 0.10) * V[:, 1] ** 2 / (0.14 * k)
        ang = rad(est.get("torsion", 0.0)) * rr
        y, z = V[:, 1].copy(), V[:, 2].copy()
        V[:, 1], V[:, 2] = y * np.cos(ang) - z * np.sin(ang), y * np.sin(ang) + z * np.cos(ang)
        res.append((tr, V, F, uu, rn, zo))
    return res


def huesos_ala(cu, p, est, lado="d"):
    """Puntos de mundo hombro→codo→muñeca→fin de la mano (ala abierta) y punta de la primaria externa."""
    k = p["ala_k"]
    loc = np.array([[0, 0, 0], [0.022 * k, -0.014 * k, 0], [0.050 * k, 0.008 * k, 0], [0.200 * k, 0, 0],
                    [(0.200 + 0.320 * p.get("prim", 1.0) * math.cos(rad(5))) * k, -0.03 * k, 0]])
    hd = cu.punto(p["hombro_t"], -p["hombro_th"] * np.pi)[0]
    c, T, U = cu.marco(p["hombro_t"])
    eje = np.array([c[0, 0], 0, c[0, 1]])
    hd = eje + (hd - eje) * est.get("hombro_k", 0.86)
    M = matriz_ala(hd, est)
    W = loc @ M[:3, :3].T + M[:3, 3]
    if lado == "i":
        W[:, 1] *= -1
    return W


def matriz_ala(hombro, est):
    base = Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    M = (Matrix.Translation(Vector(hombro)) @ Matrix.Rotation(rad(est.get("c", 0)), 4, "Y")
         @ Matrix.Rotation(rad(est.get("b", 0)), 4, "Z") @ Matrix.Rotation(rad(-est.get("e", 0)), 4, "X")
         @ base @ Matrix.Rotation(rad(est.get("p", 0)), 4, "X"))
    return np.array(M)


def alas(cu, p, A, rng):
    hd = cu.punto(p["hombro_t"], -p["hombro_th"] * np.pi)[0]
    c, T, U = cu.marco(p["hombro_t"])
    eje = np.array([c[0, 0], 0, c[0, 1]])
    hd0 = hd
    for est in p["alas"]:
        hd = eje + (hd0 - eje) * est.get("hombro_k", 0.86)
        piezas = ala_local(p, est, np.random.default_rng(7))
        suf = "_f" if est.get("fantasma") else ""
        for lado in est.get("lados", "di"):
            e2 = dict(est)
            if lado == "i":
                for kk in ("e", "b", "p"):
                    e2[kk] = est.get(kk, 0) + est.get("d" + kk, 0)
            M = matriz_ala(hd, e2)
            for tr, V, F, uu, rn, zo in piezas:
                Vw = V @ M[:3, :3].T + M[:3, 3]
                A[tr + suf].add(Vw, F, uu, rn, zo, espejo=(lado == "i"), alfa=est.get("alfa", 1.0))


# ------------------------------------------------------------------ cola

def cola(cu, p, A, rng):
    c, T, U = cu.marco(0.03)
    b2 = -T[0]
    d = rad(p["cola_cabeceo"])
    bx, bz = b2[0] * math.cos(d) - b2[1] * math.sin(d), b2[0] * math.sin(d) + b2[1] * math.cos(d)
    X = np.array([bx, 0, bz])
    Z = np.array([bz, 0, -bx])
    Y = np.cross(Z, X)
    O0 = np.array([c[0, 0], 0, c[0, 1]]) + Z * 0.004
    Ls, Ws = p["cola_L"], p["cola_W"]
    n = 2 * len(Ls)
    for i in range(n):
        s = (i - (n - 1) / 2) / ((n - 1) / 2)
        m = int(abs(i - (n - 1) / 2))
        be = rad(p["cola_abanico"] / 2) * s
        Xf = X * math.cos(be) + Y * math.sin(be)
        Yf = -X * math.sin(be) + Y * math.cos(be)
        ro = -s * rad(p.get("cola_tienda", 10))
        Yr = Yf * math.cos(ro) + Z * math.sin(ro)
        Zr = Z * math.cos(ro) - Yf * math.sin(ro)
        L = Ls[m]
        largo = L > 0.5
        fp = p["cola_forma"](m)
        v, F, uu = pluma(L, Ws[m], nu=(34 if largo else 16), nv=6, b=fp.get("b", 0.12), pp=fp["pp"], q=fp["q"],
                         comba=0.22, curva=p.get("cola_curva", 0.03) * (L / max(Ls)) * fp.get("kc", 1.0),
                         hoz=s * p.get("cola_lira", 0.03) * fp.get("kh", 1.0), grosor=fp.get("grosor", 0.10),
                         onda=p.get("cola_onda", 0.0) * fp.get("ko", 0.0), raquis=0.07, wmin=0.10,
                         giro=s * rad(p.get("cola_giro", 0.0)) * fp.get("kg", 0.0))
        O = O0 + Y * 0.012 * s - Z * 0.0022 * m
        A["vuelo"].add(coloca(v, O, Xf, Yr, Zr), F, uu, rng.random(), 1.0)


# ------------------------------------------------------------------ patas (recogidas)

def patas(cu, p, A):
    for s in (1, -1):
        P = cu.punto(0.20, s * 0.93 * np.pi)[0]
        c, T, U = cu.marco(0.20)
        Tv = np.array([T[0, 0], 0, T[0, 1]])
        Uv = np.array([U[0, 0], 0, U[0, 1]])
        for d in (-1, 0, 1):
            u = np.linspace(0, 1, 7)[:, None]
            lat = np.array([0, s * 0.004 * d + 0.0, 0])
            Pd = P + lat + (-Uv * 0.012 * np.sin(u * 2.4) - Tv * 0.016 * u * (1 - 0.5 * u) + lat * u * 1.5)
            V, F = _tubo(Pd, lerp(0.0022, 0.0008, u[:, 0]), lerp(0.0022, 0.0008, u[:, 0]), lados=6)
            A["pico"].add(V, F, 0.5, 0.5, 0.5)


# ------------------------------------------------------------------ construir

TRACTOS = ["contorno", "gorguera", "corona", "vuelo", "coberteras", "pico", "ojo", "cornea", "vuelo_f",
           "coberteras_f"]


def construir(p, mats, nombre="ave", loc=(0, 0, 0), rotz=0.0, contorno=True, semilla=3):
    """mats: {tracto|'cuerpo': material}. Devuelve (raíz, cuenta)."""
    rng = np.random.default_rng(semilla)
    cu = Cuerpo(p)
    A = {t: Acum() for t in TRACTOS}
    raiz = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(raiz)
    objs = [cu.malla()]
    objs[0].data.materials.append(mats["cuerpo"])
    pico(cu, p, A)
    oc = ojos(cu, p, A)
    cuenta = plumaje(cu, p, A, rng, oc) if contorno else {}
    alas(cu, p, A, rng)
    cola(cu, p, A, rng)
    patas(cu, p, A)
    for t in TRACTOS:
        ob = A[t].objeto(f"{nombre}-{t}")
        if ob is not None:
            ob.data.materials.append(mats.get(t, mats["cuerpo"]))
            objs.append(ob)
            cuenta[t + "_caras"] = len(ob.data.polygons)
    for o in objs:
        o.parent = raiz
    raiz.location = loc
    raiz.rotation_euler = (0, 0, rotz)
    return raiz, cuenta


def encuadre(raiz, margen=1.12, solidos=False):
    """Centro (x,0,z) y ancho de encuadre para una cámara en -Y, desde la caja del ave ya girada."""
    R = np.array(raiz.rotation_euler.to_matrix())
    lo, hi = np.array([1e9, 1e9]), np.array([-1e9, -1e9])
    for o in raiz.children:
        if o.type != "MESH" or (solidos and o.name.endswith("_f")):
            continue
        v = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        w = v @ R.T
        xz = np.stack([w[:, 0] + raiz.location[0], w[:, 2] + raiz.location[2]], -1)
        lo, hi = np.minimum(lo, xz.min(0)), np.maximum(hi, xz.max(0))
    c = (lo + hi) / 2
    return (float(c[0]), 0.0, float(c[1])), float(max(hi - lo)) * margen, (lo, hi)


def borrar(raiz):
    for o in list(raiz.children):
        me = o.data
        bpy.data.objects.remove(o)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.objects.remove(raiz)


# ------------------------------------------------------------------ materiales

def _ent(nodo, ident):
    return next(s for s in nodo.inputs if s.identifier == ident)


def _nuevo(nombre):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def _principled(nt, **kw):
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    for k, v in kw.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
        else:
            print("AVISO: Principled sin entrada", k)
    return b


def mat_plano(nombre, color, emision=True):
    m, nt, out = _nuevo(nombre)
    if emision:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs["Color"].default_value = (*color, 1)
    else:
        e = _principled(nt, **{"Base Color": (*color, 1), "Roughness": 0.75})
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def mat_simple(nombre, **kw):
    m, nt, out = _nuevo(nombre)
    b = _principled(nt, **kw)
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def mat_pluma(nombre, dorsal, ventral, base_osc=0.35, var=0.35, alfa=None, **kw):
    """Color por pluma desde el atributo «pluma» (R=u a lo largo, G=azar, B=zona dorsal→ventral)."""
    m, nt, out = _nuevo(nombre)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "pluma"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Color"], sep.inputs[0])
    mz = nt.nodes.new("ShaderNodeMix")
    mz.data_type = "RGBA"
    _ent(mz, "A_Color").default_value = (*dorsal, 1)
    _ent(mz, "B_Color").default_value = (*ventral, 1)
    rz = nt.nodes.new("ShaderNodeMapRange")
    rz.inputs["From Min"].default_value = 0.45
    rz.inputs["From Max"].default_value = 0.85
    nt.links.new(sep.outputs[2], rz.inputs["Value"])
    nt.links.new(rz.outputs[0], _ent(mz, "Factor_Float"))
    # valor = (base_osc + (1-base_osc)·u) · (1 - var/2 + var·azar)
    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY_ADD"
    nt.links.new(sep.outputs[0], m1.inputs[0])
    m1.inputs[1].default_value = 1 - base_osc
    m1.inputs[2].default_value = base_osc
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY_ADD"
    nt.links.new(sep.outputs[1], m2.inputs[0])
    m2.inputs[1].default_value = var
    m2.inputs[2].default_value = 1 - var / 2
    m3 = nt.nodes.new("ShaderNodeMath")
    m3.operation = "MULTIPLY"
    nt.links.new(m1.outputs[0], m3.inputs[0])
    nt.links.new(m2.outputs[0], m3.inputs[1])
    mv = nt.nodes.new("ShaderNodeMix")
    mv.data_type = "RGBA"
    mv.blend_type = "MULTIPLY"
    _ent(mv, "Factor_Float").default_value = 1.0
    nt.links.new(mz.outputs["Result"] if False else mz.outputs[2], _ent(mv, "A_Color"))
    nt.links.new(m3.outputs[0], _ent(mv, "B_Color"))
    b = _principled(nt, **kw)
    nt.links.new(mv.outputs[2], b.inputs["Base Color"])
    sh = b.outputs[0]
    if alfa is not None:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mx = nt.nodes.new("ShaderNodeMixShader")
        ma = nt.nodes.new("ShaderNodeMath")     # opacidad = alfa del material × alfa de la copia
        ma.operation = "MULTIPLY"
        ma.inputs[1].default_value = alfa
        nt.links.new(at.outputs["Alpha"], ma.inputs[0])
        nt.links.new(ma.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(sh, mx.inputs[2])
        sh = mx.outputs[0]
    nt.links.new(sh, out.inputs["Surface"])
    return m


def mat_optico(nombre, rampa, rugosidad=0.2, emision=0.0, blend=0.5, metal=1.0, capa=0.0):
    """Escama óptica: el color depende del ángulo entre la normal y la cámara.
    rampa: [(pos 0=de frente … 1=rasante, (r,g,b))]."""
    m, nt, out = _nuevo(nombre)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    cr = nt.nodes.new("ShaderNodeValToRGB")
    el = cr.color_ramp.elements
    while len(el) < len(rampa):
        el.new(0.5)
    for e, (pos, col) in zip(el, rampa):
        e.position = pos
        e.color = (*col, 1)
    nt.links.new(lw.outputs["Facing"], cr.inputs[0])
    b = _principled(nt, **{"Metallic": metal, "Roughness": rugosidad, "Coat Weight": capa, "Coat Roughness": 0.06,
                           "Emission Strength": emision})
    nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    nt.links.new(cr.outputs[0], b.inputs["Emission Color"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


def mat_pluma_nat(nombre, rampa, ventral, barbas=30.0, sesgo=2.5, relieve=0.5, deshilado=0.72, metal=0.6,
                  rugosidad=0.36, rug_ventral=0.6, translucido=0.0, col_trans=(0.2, 0.25, 0.35), raquis=None,
                  base_osc=0.4, var=0.4, alfa=None, blend=0.45, z0=0.45, z1=0.85, punta=None, extra=None,
                  azar_angulo=0.30):
    """Pluma natural por sombreado, sobre la lámina de cada pluma (atributos «pluma» y «pluma2»):
    barbas en espiga (relieve), raquis, borde deshilachado por transparencia, color dorsal según el
    ángulo de visión (rampa 0=de frente … 1=rasante) y vientre mate. Sin emisión."""
    m, nt, out = _nuevo(nombre)
    N, L = nt.nodes.new, nt.links.new

    def mat(op, a=None, b=None, c=None):
        n = N("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                L(x, n.inputs[i])
        return n.outputs[0]

    def mezcla(fac, a, b, modo="MIX"):
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = modo
        for ident, x in (("Factor_Float", fac), ("A_Color", a), ("B_Color", b)):
            s = _ent(n, ident)
            if isinstance(x, (int, float)):
                s.default_value = x
            elif isinstance(x, tuple):
                s.default_value = (*x, 1)
            else:
                L(x, s)
        return n.outputs[2]

    at = N("ShaderNodeAttribute")
    at.attribute_name = "pluma"
    at2 = N("ShaderNodeAttribute")
    at2.attribute_name = "pluma2"
    sep = N("ShaderNodeSeparateColor")
    L(at.outputs["Color"], sep.inputs[0])
    sep2 = N("ShaderNodeSeparateColor")
    L(at2.outputs["Color"], sep2.inputs[0])
    u, azar, zona = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    av = mat("ABSOLUTE", sep2.outputs[0])
    # barbas en espiga: fase = u·barbas + |v|·sesgo
    fase = mat("ADD", mat("MULTIPLY", u, barbas), mat("MULTIPLY", av, sesgo))
    onda = mat("SINE", mat("MULTIPLY", fase, 6.2832))
    # mechones (frecuencia baja, desfasada por pluma) para el borde deshilachado
    fase2 = mat("ADD", mat("ADD", mat("MULTIPLY", u, barbas / 4.3), mat("MULTIPLY", av, sesgo / 3)),
                mat("MULTIPLY", azar, 7.0))
    mech = mat("SINE", mat("MULTIPLY", fase2, 6.2832))
    borde = mat("GREATER_THAN", mat("ADD", av, mat("MULTIPLY", mech, 0.16)), deshilado + 0.16)
    hueco = mat("MULTIPLY", borde, mat("GREATER_THAN", onda, -0.2))
    opac = mat("SUBTRACT", 1.0, hueco)
    # color
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend
    cr = N("ShaderNodeValToRGB")
    el = cr.color_ramp.elements
    while len(el) < len(rampa):
        el.new(0.5)
    for e_, (pos, col) in zip(el, rampa):
        e_.position = pos
        e_.color = (*col, 1)
    # cada pluma mira un poco distinto: el destello se rompe pluma a pluma
    L(mat("ADD", lw.outputs["Facing"], mat("MULTIPLY_ADD", azar, azar_angulo, -azar_angulo / 2)), cr.inputs[0])
    rz = N("ShaderNodeMapRange")
    rz.inputs["From Min"].default_value = z0
    rz.inputs["From Max"].default_value = z1
    L(zona, rz.inputs["Value"])
    fz = rz.outputs[0]
    col = mezcla(fz, cr.outputs[0], ventral)
    if punta is not None:   # la punta de la pluma vira a otro color: (color, u donde empieza)
        rp = N("ShaderNodeMapRange")
        rp.inputs["From Min"].default_value = punta[1]
        rp.inputs["From Max"].default_value = 1.0
        L(u, rp.inputs["Value"])
        col = mezcla(rp.outputs[0], col, punta[0])
    valor = mat("MULTIPLY", mat("MULTIPLY_ADD", u, 1 - base_osc, base_osc), mat("MULTIPLY_ADD", azar, var, 1 - var / 2))
    valor = mat("MULTIPLY", valor, mat("MULTIPLY_ADD", onda, 0.10, 0.90))
    col = mezcla(1.0, col, valor, "MULTIPLY")
    if raquis is not None:
        col = mezcla(mat("LESS_THAN", av, 0.07), col, raquis)
    bp = N("ShaderNodeBump")
    bp.inputs["Strength"].default_value = relieve
    bp.inputs["Distance"].default_value = 0.0006
    L(onda, bp.inputs["Height"])
    b = _principled(nt, **{**{"Coat Weight": 0.0, "Sheen Weight": 0.12, "Sheen Roughness": 0.4}, **(extra or {})})
    L(col, b.inputs["Base Color"])
    L(bp.outputs[0], b.inputs["Normal"])
    L(mat("MULTIPLY", mat("SUBTRACT", 1.0, fz), metal), b.inputs["Metallic"])
    L(mat("ADD", rugosidad, mat("MULTIPLY", fz, rug_ventral - rugosidad)), b.inputs["Roughness"])
    sh = b.outputs[0]
    if translucido > 0:
        tl = N("ShaderNodeBsdfTranslucent")
        tl.inputs["Color"].default_value = (*col_trans, 1)
        L(bp.outputs[0], tl.inputs["Normal"])
        mx = N("ShaderNodeMixShader")
        mx.inputs[0].default_value = translucido
        L(sh, mx.inputs[1])
        L(tl.outputs[0], mx.inputs[2])
        sh = mx.outputs[0]
    if alfa is not None:
        opac = mat("MULTIPLY", opac, mat("MULTIPLY", at.outputs["Alpha"], alfa))
    tr = N("ShaderNodeBsdfTransparent")
    mx = N("ShaderNodeMixShader")
    L(opac, mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1])
    L(sh, mx.inputs[2])
    L(mx.outputs[0], out.inputs["Surface"])
    return m


def mats_uniforme(m):
    d = {t: m for t in TRACTOS}
    d["cuerpo"] = m
    return d


def mats_arcilla():
    """Arcilla con dos valores: las piezas ópticas un punto más claras, para leer los tractos."""
    a = mat_simple("arcilla", **{"Base Color": (0.42, 0.42, 0.42, 1), "Roughness": 0.62})
    o = mat_simple("arcilla-optica", **{"Base Color": (0.62, 0.62, 0.62, 1), "Roughness": 0.35})
    osc = mat_simple("arcilla-osc", **{"Base Color": (0.08, 0.08, 0.08, 1), "Roughness": 0.35})
    d = mats_uniforme(a)
    d["gorguera"] = d["corona"] = o
    d["ojo"] = d["pico"] = osc
    return d


# ------------------------------------------------------------------ escena

def limpiar(res=(640, 400), muestras=32, transparente=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = muestras
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.transmission_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:  # noqa: BLE001
        print("AVISO denoiser:", e)
        sc.cycles.use_denoising = False
    sc.render.film_transparent = transparente
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception as e:  # noqa: BLE001
        print("AVISO vista:", e)
    os.makedirs(SAL, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    return sc


def mundo(color=(0.002, 0.003, 0.006), fuerza=1.0, camara_color=None):
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = fuerza
    if camara_color is None:
        nt.links.new(bg.outputs[0], out.inputs[0])
    else:
        bg2 = nt.nodes.new("ShaderNodeBackground")
        bg2.inputs[0].default_value = (*camara_color, 1)
        lp = nt.nodes.new("ShaderNodeLightPath")
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
        nt.links.new(bg.outputs[0], mx.inputs[1])
        nt.links.new(bg2.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    bpy.context.scene.world = w
    return w


def camara(pos, mira, lente=85, orto=None, dof=None):
    cd = bpy.data.cameras.new("cam")
    if orto:
        cd.type = "ORTHO"
        cd.ortho_scale = orto
    cd.lens = lente
    cd.clip_start, cd.clip_end = 0.01, 100
    cam = bpy.data.objects.new("cam", cd)
    cam.location = pos
    d = Vector(mira) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if dof:
        cd.dof.use_dof = True
        cd.dof.focus_distance = d.length if dof[0] is None else dof[0]
        cd.dof.aperture_fstop = dof[1]
    sc = bpy.context.scene
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def area(nombre, pos, mira, potencia, tam, color=(1, 1, 1), spread=None):
    ld = bpy.data.lights.new(nombre, "AREA")
    ld.energy = potencia
    ld.size = tam
    ld.color = color
    if spread is not None:
        ld.spread = rad(spread)
    ob = bpy.data.objects.new(nombre, ld)
    ob.location = pos
    ob.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def halo(cam, dist, radio, fuerza, color=(0.05, 0.12, 0.35), dx=0.0, dy=0.0):
    """Disco tenue detrás del sujeto, solo visible a cámara: contraluz de atmósfera."""
    me = bpy.data.meshes.new("halo")
    r = radio * 5   # el plano cubre todo el encuadre; el degradado ocupa solo el radio pedido
    me.from_pydata([(-r, -r, 0), (r, -r, 0), (r, r, 0), (-r, r, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="uv")
    for i, co in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = co
    m, nt, out = _nuevo("halo")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-5, -5, 0)
    mp.inputs["Scale"].default_value = (10, 10, 1)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "QUADRATIC_SPHERE"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    mu = nt.nodes.new("ShaderNodeMath")
    mu.operation = "MULTIPLY"
    mu.inputs[1].default_value = fuerza
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    nt.links.new(mp.outputs[0], gr.inputs[0])
    nt.links.new(gr.outputs["Fac"], mu.inputs[0])
    nt.links.new(mu.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    me.materials.append(m)
    ob = bpy.data.objects.new("halo", me)
    ob.parent = cam
    ob.location = (dx, dy, -dist)
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"):
        setattr(ob, a, False)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def rotulo(cam, texto, color=(0.55, 0.6, 0.7), alto=0.055, esquina="ii"):
    sc = bpy.context.scene
    cd = cam.data
    d = 0.05
    rx, ry = sc.render.resolution_x, sc.render.resolution_y
    if cd.type == "ORTHO":
        d = 0.5
        mw = cd.ortho_scale / 2 * (1 if rx >= ry else rx / ry)
    else:
        mw = d * cd.sensor_width / (2 * cd.lens) * (1 if rx >= ry else rx / ry)
    mh = mw * ry / rx
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = texto
    cu.size = mh * 2 * alto
    cu.materials.append(mat_plano("rot", color))
    ob = bpy.data.objects.new("rotulo", cu)
    ob.parent = cam
    ob.location = (-mw * 0.96, (-mh * 0.93) if esquina == "ii" else (mh * 0.86), -d)
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"):
        setattr(ob, a, False)
    sc.collection.objects.link(ob)
    return ob


def _solo_camara(ob):
    for a in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow"):
        setattr(ob, a, False)


def proy(cam, P):
    """Punto de mundo → (x, y) en el espacio local de una cámara ortográfica."""
    bpy.context.view_layer.update()
    v = cam.matrix_world.inverted() @ Vector(P)
    return (v.x, v.y)


def texto_cam(cam, s, x, y, alto, color=(0.75, 0.8, 0.9), prof=0.3, centro=False):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = s
    cu.size = alto
    if centro:
        cu.align_x = "CENTER"
    cu.materials.append(mat_plano("tinta", color))
    ob = bpy.data.objects.new("texto", cu)
    ob.parent = cam
    ob.location = (x, y, -prof)
    _solo_camara(ob)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def linea_cam(cam, a, b, grosor, color=(0.75, 0.8, 0.9), prof=0.32):
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-9) * grosor / 2
    me = bpy.data.meshes.new("linea")
    me.from_pydata([(*(a - n), 0), (*(b - n), 0), (*(b + n), 0), (*(a + n), 0)], [], [(0, 1, 2, 3)])
    me.materials.append(mat_plano("tinta-l", color))
    ob = bpy.data.objects.new("linea", me)
    ob.parent = cam
    ob.location = (0, 0, -prof)
    _solo_camara(ob)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def luz_experiencia(centro=(0, 0, 0), k=1.0, lado=1, principal=130, borde=320, relleno=5, alto=0.95,
                    color_borde=(0.75, 0.86, 1.0)):
    """La luz de la experiencia: principal lateral, contraluz de borde, relleno mínimo. La cámara
    se supone en -Y. lado=1: principal desde la izquierda de cámara."""
    c = Vector(centro)
    return [
        area("principal", c + Vector((-1.25 * lado, -1.0, alto)) * k, c, principal * k * k, 0.9 * k, (1.0, 0.97, 0.94)),
        area("borde", c + Vector((0.9 * lado, 1.5, 0.75)) * k, c, borde * k * k, 0.5 * k, color_borde),
        area("relleno", c + Vector((0.6 * lado, -1.4, -0.9)) * k, c, relleno * k * k, 1.6 * k, (0.5, 0.65, 1.0)),
    ]


def render(ruta, muestras=None):
    sc = bpy.context.scene
    if muestras:
        sc.cycles.samples = muestras
    sc.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    print("ESCRITO", ruta, os.path.getsize(ruta), "bytes")
    return ruta


def leer(ruta):
    img = bpy.data.images.load(ruta, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def guardar(arr, ruta):
    h, w = arr.shape[:2]
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(arr[..., :3], 0, 1)
    img = bpy.data.images.new("salida", w, h, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.filepath_raw = ruta
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    print("ESCRITO", ruta, os.path.getsize(ruta), "bytes")


def hoja(rutas, columnas, salida):
    im = [leer(r)[..., :3] for r in rutas]
    filas = []
    for i in range(0, len(im), columnas):
        f = im[i:i + columnas]
        while len(f) < columnas:
            f.append(np.zeros_like(im[0]))
        filas.append(np.hstack(f))
    guardar(np.vstack(filas), salida)


def reducir(ruta, salida, factor=2):
    a = leer(ruta)[..., :3]
    h, w = a.shape[:2]
    a = a[:h - h % factor, :w - w % factor].reshape(h // factor, factor, w // factor, factor, 3).mean(axis=(1, 3))
    guardar(a, salida)
