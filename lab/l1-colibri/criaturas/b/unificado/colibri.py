"""ES-0036 — colibrí unificado: silueta, pose y paleta del modelo de A + plumaje por tractos de B.

De A (solo lectura, /work/criaturas/a/): anatomía y poses (conceptos_a.c1 / pose), ala de 10 primarias y
6 secundarias, cola de 10 rectrices, ojos con córnea, los cuatro materiales (mats_natural).
De B: el plumaje del cuerpo. Una nube de puntos guía generada por fórmula, EN FILAS imbricadas, con
campos por punto (flujo, normal, escala, tipo, azar, zona); un árbol de Geometry Nodes instancia el molde
de cada tipo y realiza. Ninguna pluma se coloca a mano. Además: capa de plumón, garganta y mejilla cian,
pico que nace de la cara, patas recogidas y plumas que visten el arranque del ala.

Como módulo (para otra escena):
    import sys; sys.path.insert(0, '/work/criaturas/b/unificado'); import colibri
    raiz, info = colibri.construir(estado='reposo', material='optico')   # raiz: vacío padre de todo
Estados: reposo (alas alzadas, lámina) · despegue · vuelo (batida con copias) · extendido · plano.
Convención de A: mira a +X, arriba +Z, ala izquierda +Y; unidad ≈ longitud del ave.

Como script: blender -b ... -P colibri.py -- vista=trescuartos material=optico res=640x480 spp=64
             out=/work/criaturas/b/unificado/salida/x.png [blend=ruta.blend] [rotulo=1]
"""
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RA = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "a")
for _d in (AQUI, RA):
    if _d not in sys.path:
        sys.path.insert(0, _d)

import bpy  # noqa: E402
import numpy as np  # noqa: E402

import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

rad = math.radians
PI = math.pi
ALIAS = {"vuelo": "desplazamiento"}
# talla de la pluma de contorno a lo largo del cuerpo (t=0 rabadilla … 1 base del pico)
TAM_T = [0.0, 0.30, 0.50, 0.66, 0.76, 0.90, 1.0]
TAM_V = [0.045, 0.041, 0.035, 0.024, 0.016, 0.0105, 0.0056]
TIPOS = ("escama", "contorno", "plumon")
CIAN = (0.02, 0.46, 0.92)


def parametros(estado="reposo"):
    p = dict(ca.pose(ca.c1(), ALIAS.get(estado, estado)))
    p.update(ojo_r=0.0100, ojo_hundido=0.62, cuenca=0.0045, ojo_t=0.934, ojo_th=0.41)
    # frente que baja hacia el pico en vez de una bola con una varilla: el final de la cabeza se afila más despacio
    # cabeza de colibrí, no esfera: cuello lleno (sin escalón), cráneo alargado hacia la nuca, mejilla, y una
    # frente que desciende en rampa hasta la base ancha del pico. Columnas: t, semiancho, dorsal, ventral.
    base = [(t, w * (1.06 if t == 0.66 else 1), a * (1.06 if t == 0.66 else 1), b * (1.06 if t == 0.66 else 1))
            for t, w, a, b in p["perfil"] if t < 0.70]
    # de frente: cráneo más estrecho que alto y mejillas en cuña hacia el pico (solo cambia el semiancho;
    # dorsal y ventral, que dibujan el perfil, quedan como estaban)
    cabeza = [(0.74, 0.0505, 0.0480, 0.0500), (0.80, 0.0482, 0.0525, 0.0490), (0.86, 0.0440, 0.0550, 0.0480),
              (0.90, 0.0392, 0.0525, 0.0450), (0.94, 0.0308, 0.0420, 0.0375), (0.97, 0.0218, 0.0300, 0.0270),
              (0.99, 0.0140, 0.0180, 0.0150), (1.00, 0.0100, 0.0112, 0.0090)]
    p["perfil"] = base + cabeza
    p["morro"] = 0.018      # el cráneo se alarga hacia delante: frente y pico en una línea continua
    return p


class Cuerpo(cc.Cuerpo):
    """El cuerpo de A con el último tramo de la línea central (cara) más largo: p['morro']."""

    def __init__(self, p):
        super().__init__(p)
        L = [0.13, 0.12, 0.055 * p["cuello"], 0.055, 0.065 + p.get("morro", 0.0)]
        A = [p["cabeceo"] - 10, p["cabeceo"], p["ang_cuello"], p["ang_cabeza"], p["ang_pico"]]
        pts = [(0.0, 0.0)]
        for l, a in zip(L, A):
            pts.append((pts[-1][0] + l * math.cos(rad(a)), pts[-1][1] + l * math.sin(rad(a))))
        self.J = np.array(pts)
        self.J = self.J - cc.spline(self.TK, self.J, 0.45)[0]
        # cuenca suave de cada ojo: la piel y las plumas se hunden alrededor, el ojo no queda saltón
        self.cuencas = []
        if p.get("cuenca"):
            c = self.c(p["ojo_t"])[0]
            eje = np.array([c[0], 0, c[1]])
            for s in (1, -1):
                E = cc.Cuerpo.punto(self, p["ojo_t"], s * p["ojo_th"] * PI)[0]
                self.cuencas.append((E, cc.unit(E - eje)))

    def punto(self, t, th, infla=0.0):
        P = super().punto(t, th, infla)
        for E, N in self.cuencas:
            g = np.exp(-np.sum((P - E) ** 2, -1) / (2.0 * self.p["ojo_r"]) ** 2)
            P = P - N[None] * (self.p["cuenca"] * g)[:, None]
        return P


# ------------------------------------------------------------------ pico y patas

def _eje_pico(cu, p, u):
    L = p["pico_L"]
    a = rad(p["ang_pico"])
    d = np.array([math.cos(a), 0, math.sin(a)])
    n = np.array([-math.sin(a), 0, math.cos(a)])
    c1 = cu.c(1.0)[0]
    base = np.array([c1[0], 0, c1[1]]) - d * 0.018
    u = np.atleast_1d(np.asarray(u, float))
    eje = base[None] + d[None] * (u[:, None] * (L + 0.018)) - n[None] * (p["pico_dec"] * L * u[:, None] ** 2)
    r = p["pico_r"] * (1 - u) ** 0.75 + 0.0011 + 0.0036 * np.exp(-(u / 0.19) ** 2)
    return eje, r, d, n


def pico(cu, p, A):
    """Pico largo y fino que nace de la cara: base ensanchada y hundida en la cabeza, dos ramas."""
    u = np.linspace(0, 1, 28)
    eje, r, d, n = _eje_pico(cu, p, u)
    for sg, kl, kv, off in ((1, 0.84, 0.64, 0.40), (-1, 0.72, 0.50, 0.52)):   # de frente, más fino que alto
        V, F = cc._tubo(eje + sg * n[None] * (off * r)[:, None], r * kl, r * kv, lados=12)
        A["pico"].add(V, F, np.repeat(u, 12), 0.5, 0.5)
    # manguito de piel emplumada: envuelve la base del pico y muere sobre él a grosor cero, sin labio ni escalón
    u = np.linspace(0.0, 0.30, 12)
    eje, r, d, n = _eje_pico(cu, p, u)
    f = _manguito(u)
    V, F = cc._tubo(eje, r * 0.84 * f, r * 1.04 * f, lados=16)
    A["manguito"].add(V, F, np.repeat(u, 16), 0.5, 0.5)


def _manguito(u):
    return 1.0 + 0.13 * np.clip(1 - np.asarray(u, float) / 0.30, 0, 1) ** 1.5


def frente_pico(cu, p, rng):
    """Plumas diminutas que montan sobre la base del pico y la funden con la cara."""
    con, gor = [], []
    Yv = np.array([0.0, 1.0, 0.0])
    for fi, (u0, L) in enumerate(((0.088, 0.0090), (0.106, 0.0082), (0.124, 0.0072), (0.142, 0.0062),
                                  (0.160, 0.0054), (0.178, 0.0048), (0.196, 0.0042), (0.214, 0.0037),
                                  (0.232, 0.0032), (0.250, 0.0028))):
        eje, r, d, n = _eje_pico(cu, p, u0)
        nn = max(8, 15 - fi)
        for i in range(nn):
            ph = 2 * PI * (i + 0.5 * (fi % 2)) / nn
            rd_ = Yv * math.cos(ph) + n * math.sin(ph)
            if abs(math.cos(ph)) > 0.86 and fi > 1:
                continue                              # la comisura queda limpia
            if fi >= 7 and math.sin(ph) < 0.35:
                continue                              # solo la frente avanza sobre el culmen
            incl = rad(4)                             # a ras del manguito: el pico nace sin collar
            X = -d * math.cos(incl) + rd_ * math.sin(incl)
            Z = rd_ * math.cos(incl) + d * math.sin(incl)
            ra = r[0] * float(_manguito(u0)) * math.hypot(0.84 * math.cos(ph), 1.04 * math.sin(ph))
            O = eje[0] + rd_ * ra
            Lk = L * (0.9 + 0.2 * rng.random())
            if math.sin(ph) < -0.25:
                gor.append((O, X, Z, Lk, Lk * 0.9, 0, rng.random(), 0.7))
            else:
                con.append((O, X, Z, Lk, Lk * 0.9, 0, rng.random(), 0.05))
    return con, gor


def ojos(cu, p, A):
    """Ojo negro con córnea, en esferas finas (el reflejo de un punto de luz se rompe en una esfera tosca).
    Devuelve centros y normales de la órbita."""
    r = p["ojo_r"]
    cen, nor = [], []
    nu, nv = 20, 32
    ph = np.linspace(0, PI, nu + 1)
    la = np.linspace(0, 2 * PI, nv, endpoint=False)
    E = np.array([[math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)] for a in ph for b in la])
    F = np.array([(i * nv + j, i * nv + j + nv, i * nv + (j + 1) % nv + nv, i * nv + (j + 1) % nv)
                  for i in range(nu) for j in range(nv)])
    c, T, U = cu.marco(p["ojo_t"])
    eje = np.array([c[0, 0], 0, c[0, 1]])
    Tv = np.array([T[0, 0], 0, T[0, 1]])
    for s in (1, -1):
        P = cu.punto(p["ojo_t"], s * p["ojo_th"] * PI)[0]
        N = cc.unit(cc.unit(P - eje) + 0.32 * Tv)     # la órbita mira algo hacia delante
        O = P - N * r * p["ojo_hundido"]
        cen.append(O)
        nor.append(N)
        A["ojo"].add(O + r * E, F, 0.5, 0.5, 0.5)
        A["cornea"].add(O + r * 1.07 * E + N * r * 0.05, F, 0.5, 0.5, 0.5)
    return cen, nor


def anillo_ojo(cu, p, cen, nor, rng):
    """Anillo fino de plumas diminutas alrededor de cada ojo, radiales."""
    out = []
    r = p["ojo_r"]
    c, T, U = cu.marco(p["ojo_t"])
    Tv = np.array([T[0, 0], 0, T[0, 1]])
    for O, N in zip(cen, nor):
        T1 = cc.unit(Tv - N * Tv.dot(N))
        T2 = np.cross(N, T1)
        for fi, (R, h, L, nn) in enumerate(((0.97, 0.50, 0.0042, 20), (1.20, 0.42, 0.0050, 22))):
            for i in range(nn):
                a = 2 * PI * (i + 0.5 * fi) / nn
                rd_ = T1 * math.cos(a) + T2 * math.sin(a)
                incl = rad(14)
                X = rd_ * math.cos(incl) + N * math.sin(incl)
                Z = N * math.cos(incl) - rd_ * math.sin(incl)
                Pb = O + N * r * h + rd_ * r * R
                Lk = L * (0.9 + 0.2 * rng.random())
                out.append((Pb, X, Z, Lk, Lk * 0.85, 0, rng.random(), 0.05))
    return out


def patas(cu, p, A):
    """Patas diminutas recogidas bajo el vientre: tarso corto y tres dedos curvados hacia atrás."""
    t0 = 0.27
    c, T, U = cu.marco(t0)
    Tv = np.array([T[0, 0], 0, T[0, 1]])
    Uv = np.array([U[0, 0], 0, U[0, 1]])
    for s in (1, -1):
        P = cu.punto(t0, s * 0.91 * PI, infla=0.010)[0]
        u = np.linspace(0, 1, 6)[:, None]
        tar = P + Uv * 0.014 * (1 - u) + Tv * 0.010 * (1 - u)          # tarso: sale del plumaje
        V, F = cc._tubo(tar, np.full(6, 0.0036), np.full(6, 0.0036), lados=8)
        A["patas"].add(V, F, 0.5, 0.5, 0.5)
        for dd in (-1, 0, 1):
            u = np.linspace(0, 1, 8)[:, None]
            lat = np.array([0, s * 0.0042 * dd, 0])
            Pd = P + lat * (0.4 + 1.4 * u) - Uv * 0.011 * np.sin(u * 2.5) - Tv * 0.024 * u * (1 - 0.45 * u)
            rr = cc.lerp(0.0032, 0.0011, u[:, 0])
            V, F = cc._tubo(Pd, rr, rr, lados=8)
            A["patas"].add(V, F, 0.5, 0.5, 0.5)


# ------------------------------------------------------------------ guía del plumaje (por fórmula)

def _ancho_gorguera(t):
    """Semiancho angular (desde la línea ventral) de la zona cian: babero, garganta y mejilla."""
    f = (t - 0.62) / (0.985 - 0.62)                  # baja hasta el pecho alto: de frente se lee como babero
    if f <= 0 or f >= 1:
        return 0.0
    return PI * float(np.interp(f, [0, 0.14, 0.36, 0.63, 0.86, 1.0], [0.08, 0.26, 0.42, 0.57, 0.54, 0.42]))


def filas_cuerpo(cu, p, ojos_c, rng, plumon=True):
    """Filas imbricadas de la rabadilla a la frente. Registro: (O, X, Z, L, W, tipo, azar, zona)."""
    reg = {"contorno": [], "gorguera": [], "plumon": []}
    t, fila = 0.030, 0
    r_ojo = p["ojo_r"]
    while t < 0.9968:
        tam = float(np.interp(t, TAM_T, TAM_V))
        cq = cu.c(np.array([t + 1e-3, t - 1e-3]))
        dcdt = np.linalg.norm(cq[0] - cq[1]) / 2e-3
        r = cu.radios(t)[0]
        circ = 2 * PI * math.sqrt((r[0] ** 2 + ((r[1] + r[2]) / 2) ** 2) / 2)
        W = tam * (1.0 if t > 0.78 else 0.94)
        n = max(9, int(round(circ / (0.47 * W))))
        th = 2 * PI * (np.arange(n) + 0.5 * (fila % 2) + rng.uniform(-0.09, 0.09, n)) / n
        tj = t + rng.uniform(-0.06, 0.06, n) * tam / dcdt
        P0 = cu.punto(tj, th)
        Pt = cu.punto(tj + 2e-3, th) - cu.punto(tj - 2e-3, th)
        Ph = cu.punto(tj, th + 1e-2) - cu.punto(tj, th - 1e-2)
        N = cc.unit(np.cross(Pt, Ph))
        D = -cc.unit(Pt)
        D = cc.unit(D - N * np.sum(D * N, -1, keepdims=True))
        thn = (th + PI) % (2 * PI) - PI
        ag = _ancho_gorguera(t)
        for k in range(n):
            ad = abs(thn[k])
            av = PI - ad
            rn = rng.random()
            cabeza = t > 0.80 or (t > 0.74 and rng.random() < (t - 0.74) / 0.06)
            gor = av < ag
            pecho = 0.38 < t < 0.78 and ad > 0.52 * PI
            if gor or cabeza:
                L = tam * ((1.22 if t > 0.80 else 1.05) if gor else 1.12)
                Wf = L * (1.0 if gor else 0.95)
                incl = rad((10 if gor else 8) + 4 * rng.random())
                tipo = 0
            elif pecho:                              # pecho: escamas redondas, algo más menudas que el dorso
                L = tam * 0.92 * (0.95 + 0.12 * rn)
                Wf = L * 1.02
                incl = rad(8 + 4 * rng.random())
                tipo = 0
            else:
                L = tam * (0.96 + 0.16 * rn)
                Wf = W * (0.96 + 0.12 * rng.random())
                incl = rad(6 + 5 * rng.random())
                tipo = 1
            fuera = False
            for oc in ojos_c:
                v = oc - P0[k]
                al = float(v.dot(D[k]))
                if np.linalg.norm(v) < r_ojo * 1.10 or (0 < al < L * 0.85 and np.linalg.norm(v - D[k] * al) < r_ojo * 0.80):
                    fuera = True
            if fuera:
                continue
            cuello = 0.63 < t < 0.81
            if cuello:
                incl = rad(4 + 4 * rng.random())     # cuello: pegadas, para que no asomen como un collar de púas
            papada = 0.66 < t < 0.87 and ad > 0.60 * PI
            if papada:                               # pliegue bajo la garganta: cortas y a ras, sin escamas sueltas
                incl = 0.0
                L *= 0.82
                Wf *= 0.82
            giro = rng.normal(0, 0.05)
            Y0 = np.cross(N[k], D[k])
            Dk = cc.unit(D[k] * math.cos(giro) + Y0 * math.sin(giro))
            X = Dk * math.cos(incl) + N[k] * math.sin(incl)
            Z = N[k] * math.cos(incl) - Dk * math.sin(incl)
            O = P0[k] - X * 0.18 * L - N[k] * (0.035 if papada else 0.02) * L
            if gor:
                borde = min(1.0, (ag - av) / (0.10 * PI))
                reg["gorguera"].append((O, X, Z, L, Wf, tipo, rn, borde))
            else:
                # el vientre mate solo cerca de la rabadilla; pecho y flancos conservan el reflejo cobalto
                zb = (1 - math.cos(thn[k])) / 2 * min(1.0, max(0.0, (0.46 - t) / 0.16))
                reg["contorno"].append((O, X, Z, L, Wf, tipo, rn, zb))
            # plumón: asoma entre fila y fila, más en flancos, vientre y cuello
            if plumon and t < 0.60:
                prob = 0.15 + 0.40 * min(1.0, max(0.0, (ad - 0.30 * PI) / (0.35 * PI)))
                if rng.random() < prob:
                    ip = rad(11 + 9 * rng.random())
                    g2 = rng.normal(0, 0.30)
                    D2 = cc.unit(D[k] * math.cos(g2) + Y0 * math.sin(g2))
                    X2 = D2 * math.cos(ip) + N[k] * math.sin(ip)
                    Z2 = N[k] * math.cos(ip) - D2 * math.sin(ip)
                    L2 = tam * (1.05 + 0.25 * rng.random())
                    reg["plumon"].append((P0[k] + D[k] * 0.22 * tam, X2, Z2, L2, L2 * 0.80, 2, rng.random(),
                                          (1 - math.cos(thn[k])) / 2))
        t += 0.36 * tam / dcdt
        fila += 1
    return reg, fila


def raiz_ala(cu, p, rng):
    """Escapulares y axilares: tres filas por cara que visten la unión del ala con el cuerpo."""
    ests = [e for e in p["alas"] if not e.get("fantasma")] or [p["alas"][len(p["alas"]) // 2]]
    est = ests[0]
    hd0 = cu.punto(p["hombro_t"], -p["hombro_th"] * PI)[0]
    c, T, U = cu.marco(p["hombro_t"])
    eje = np.array([c[0, 0], 0, c[0, 1]])
    hd = eje + (hd0 - eje) * est.get("hombro_k", 0.86)
    k = p["ala_k"]
    out = []
    for lado in est.get("lados", "di"):
        e2 = dict(est)
        if lado == "i":
            for kk in ("e", "b", "p"):
                e2[kk] = est.get(kk, 0) + est.get("d" + kk, 0)
        M = cc.matriz_ala(hd, e2)
        R, o = M[:3, :3], M[:3, 3]
        esp = np.array([1.0, -1.0 if lado == "i" else 1.0, 1.0])
        for cara in (1, -1):
            for fi, (x0, L, zz) in enumerate(((-0.004, 0.046, 0.0070), (0.010, 0.038, 0.0090), (0.024, 0.030, 0.0105))):
                nn = 6
                for i in range(nn):
                    f = (i + 0.5 * (fi % 2)) / nn
                    ang = rad(58 + 26 * f + rng.normal(0, 3))
                    Xl = np.array([math.cos(ang), -math.sin(ang), 0.05 * cara])
                    Zl = np.array([0.0, 0.0, float(cara)])
                    Ol = np.array([x0 * k, (0.020 - 0.082 * f) * k, zz * k * cara * (1 - 0.3 * f)])
                    Lk = L * k * (0.9 + 0.2 * rng.random())
                    out.append(((R @ Ol + o) * esp, cc.unit(R @ Xl) * esp, (R @ Zl) * esp, Lk, Lk * 0.60, 1,
                                rng.random(), 0.10 if cara > 0 else 0.45))
    return out


# ------------------------------------------------------------------ moldes y árbol de nodos

def _moldes():
    defs = dict(
        escama=dict(nu=6, nv=4, b=0.30, pp=5.0, q=0.5, comba=0.14, curva=0.05, grosor=0.085),
        contorno=dict(nu=7, nv=4, b=0.32, pp=5.0, q=0.5, comba=0.18, curva=0.14, grosor=0.05),
        plumon=dict(nu=7, nv=4, b=0.45, pp=3.0, q=0.6, comba=0.10, curva=0.06, grosor=0.02, wmin=0.02),
    )
    obs = []
    for nom in TIPOS:
        V, F, uu = cc.pluma(1.0, 1.0, **defs[nom])
        me = bpy.data.meshes.new("molde_" + nom)
        me.from_pydata(V.tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.attributes.new("pu", "FLOAT", "POINT").data.foreach_set("value", uu[:, 0].astype(np.float32))
        me.attributes.new("pv", "FLOAT", "POINT").data.foreach_set("value", uu[:, 1].astype(np.float32))
        me.update()
        ob = bpy.data.objects.new("molde_" + nom, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.hide_render = True
        obs.append(ob)
    return obs


def _s(sockets, nombre):
    return next(s for s in sockets if s.name == nombre and s.enabled)


def _arbol(nombre, moldes):
    nt = bpy.data.node_groups.new(nombre, "GeometryNodeTree")
    nt.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    nt.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = nt.nodes.new, nt.links.new

    def atr(nom, tipo):
        x = N("GeometryNodeInputNamedAttribute")
        x.data_type = tipo
        x.inputs["Name"].default_value = nom
        return _s(x.outputs, "Attribute")

    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    mp = N("GeometryNodeMeshToPoints")
    L(gi.outputs[0], mp.inputs["Mesh"])
    az = N("FunctionNodeAlignRotationToVector")
    az.axis = "Z"
    L(atr("nrm", "FLOAT_VECTOR"), az.inputs["Vector"])
    al = N("FunctionNodeAlignRotationToVector")
    al.axis = "X"
    al.pivot_axis = "Z"
    L(az.outputs[0], al.inputs["Rotation"])
    L(atr("flujo", "FLOAT_VECTOR"), al.inputs["Vector"])
    jn = N("GeometryNodeJoinGeometry")
    for k, molde in enumerate(moldes):          # un molde por tipo; el campo «tipo» elige el suyo
        cmp_ = N("ShaderNodeMath")
        cmp_.operation = "COMPARE"
        cmp_.inputs[1].default_value = float(k)
        cmp_.inputs[2].default_value = 0.5
        L(atr("tipo", "FLOAT"), cmp_.inputs[0])
        oi = N("GeometryNodeObjectInfo")
        oi.inputs["Object"].default_value = molde
        io = N("GeometryNodeInstanceOnPoints")
        L(mp.outputs["Points"], io.inputs["Points"])
        L(cmp_.outputs[0], io.inputs["Selection"])
        L(oi.outputs["Geometry"], io.inputs["Instance"])
        L(al.outputs[0], io.inputs["Rotation"])
        L(atr("escala", "FLOAT_VECTOR"), io.inputs["Scale"])
        L(io.outputs[0], jn.inputs[0])
    rz = N("GeometryNodeRealizeInstances")
    L(jn.outputs[0], rz.inputs["Geometry"])
    L(rz.outputs[0], go.inputs[0])
    return nt


def emplumar(nombre, regs, moldes, mat):
    """Nube guía con campos → Geometry Nodes → malla realizada con los atributos que lee el sombreador."""
    if not regs:
        return None
    f32 = np.float32
    me = bpy.data.meshes.new(nombre + "_guia")
    me.from_pydata([tuple(map(float, r[0])) for r in regs], [], [])

    def at(n, tipo, campo, datos):
        me.attributes.new(n, tipo, "POINT").data.foreach_set(campo, np.asarray(datos, f32).ravel())

    at("flujo", "FLOAT_VECTOR", "vector", [r[1] for r in regs])
    at("nrm", "FLOAT_VECTOR", "vector", [r[2] for r in regs])
    at("escala", "FLOAT_VECTOR", "vector", [(r[3], r[4], r[4]) for r in regs])
    at("tipo", "FLOAT", "value", [r[5] for r in regs])
    at("azar", "FLOAT", "value", [r[6] for r in regs])
    at("zonab", "FLOAT", "value", [r[7] for r in regs])
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new("plumaje", "NODES")
    m.node_group = _arbol("gn_" + nombre, moldes)
    deps = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    ob.modifiers.clear()
    ob.data = me2
    bpy.data.meshes.remove(me)
    nv = len(me2.vertices)

    def lee(n):
        a = me2.attributes.get(n)
        out = np.zeros(nv, f32)
        if a is None or len(a.data) != nv:
            print("AVISO: atributo ausente tras realizar:", n)
            return out
        a.data.foreach_get("value", out)
        return out

    C = np.ones((nv, 4), f32)
    C[:, 0], C[:, 1], C[:, 2] = lee("pu"), lee("azar"), lee("zonab")
    C2 = np.zeros((nv, 4), f32)
    C2[:, 0] = lee("pv")
    me2.color_attributes.new("pluma", "FLOAT_COLOR", "POINT").data.foreach_set("color", C.ravel())
    me2.color_attributes.new("pluma2", "FLOAT_COLOR", "POINT").data.foreach_set("color", C2.ravel())
    me2.polygons.foreach_set("use_smooth", [True] * len(me2.polygons))
    me2.materials.clear()
    me2.materials.append(mat)
    me2.name = nombre
    me2.update()
    return ob


# ------------------------------------------------------------------ materiales

def mat_garganta(nombre, rugosidad=0.30, metal=1.0, capa=0.0, transmision=0.0):
    """Garganta y mejilla: cian de frente, cobalto al sesgo; el destello se rompe pluma a pluma y se
    funde con el cobalto en el borde de la zona. Sin emisión. Lee «pluma» (R=u, G=azar, B=borde)."""
    m, nt, out = cc._nuevo(nombre)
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

    at = N("ShaderNodeAttribute")
    at.attribute_name = "pluma"
    sep = N("ShaderNodeSeparateColor")
    L(at.outputs["Color"], sep.inputs[0])
    u, azar, borde = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    lw = N("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.42
    f = mat("ADD", lw.outputs["Facing"], mat("MULTIPLY_ADD", azar, 0.34, -0.17))
    f = mat("ADD", f, mat("MULTIPLY", mat("SUBTRACT", 1.0, borde), 0.42))
    cr = N("ShaderNodeValToRGB")
    rampa = [(0.0, CIAN), (0.38, (0.02, 0.30, 0.86)), (0.66, ca.COBALTO), (0.86, ca.ULTRAMAR), (1.0, (0.004, 0.008, 0.05))]
    el = cr.color_ramp.elements
    while len(el) < len(rampa):
        el.new(0.5)
    for e_, (pos, col) in zip(el, rampa):
        e_.position = pos
        e_.color = (*col, 1)
    L(f, cr.inputs[0])
    val = mat("MULTIPLY", mat("MULTIPLY_ADD", u, 0.6, 0.4), mat("MULTIPLY_ADD", azar, 0.5, 0.75))
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    cc._ent(mx, "Factor_Float").default_value = 1.0
    L(cr.outputs[0], cc._ent(mx, "A_Color"))
    L(val, cc._ent(mx, "B_Color"))
    b = cc._principled(nt, **{"Metallic": metal, "Roughness": rugosidad, "Coat Weight": capa, "Coat Roughness": 0.06,
                              "Transmission Weight": transmision})
    L(mx.outputs[2], b.inputs["Base Color"])
    L(b.outputs[0], out.inputs["Surface"])
    return m


GARGANTA = dict(optico=dict(rugosidad=0.30), laca=dict(rugosidad=0.20, capa=1.0),
                cristal=dict(rugosidad=0.12, metal=0.35, capa=1.0, transmision=0.3),
                satinado=dict(rugosidad=0.36, metal=0.8))


def materiales(variante="optico"):
    """Los cuatro materiales de A sobre el mismo modelo, con tres retoques comunes: el violeta solo
    en la punta de primarias y rectrices, garganta ancha, y plumón (solo en óptico y satinado)."""
    m = ca.mats_natural(variante)
    for nom in ("vuelo", "vuelo_f"):
        for nd in m[nom].node_tree.nodes:
            if nd.type == "MAP_RANGE" and abs(nd.inputs["From Min"].default_value - 0.66) < 1e-4:
                nd.inputs["From Min"].default_value = 0.80
            if nd.type == "BSDF_TRANSLUCENT":
                nd.inputs["Color"].default_value = (0.10, 0.12, 0.50, 1)
    m["gorguera_b"] = mat_garganta("garganta", **GARGANTA[variante])
    if variante == "optico":
        # contorno del cuerpo: barbas más finas y borde blando más estrecho que en A (de cerca, el borde
        # deshilachado a 30 barbas se leía como un peine)
        dorso = [(0.0, ca.COBALTO), (0.34, ca.ULTRAMAR), (0.72, (0.008, 0.014, 0.09)), (1.0, (0.003, 0.004, 0.02))]
        m["contorno"] = cc.mat_pluma_nat("contorno-b", dorso, (0.012, 0.030, 0.17), barbas=96, sesgo=8.0, relieve=0.06,
                                         deshilado=0.86, metal=0.62, rugosidad=0.34, rug_ventral=0.5, base_osc=0.30,
                                         var=0.45, z0=0.60, z1=0.92)
    if variante in ("optico", "satinado"):
        m["plumon"] = cc.mat_pluma_nat(
            "plumon", [(0.0, (0.012, 0.040, 0.24)), (1.0, (0.006, 0.014, 0.09))], (0.012, 0.030, 0.15), barbas=20,
            sesgo=3.0, relieve=0.25, deshilado=0.16, metal=0.0, rugosidad=0.8, translucido=0.20,
            col_trans=(0.03, 0.07, 0.30), base_osc=0.55, var=0.4, z0=5, z1=6,
            extra={"Sheen Weight": 0.2, "Sheen Roughness": 0.5, "Sheen Tint": (0.2, 0.4, 1.0, 1)})
    m["pico"] = cc.mat_simple("pico", **{"Base Color": (0.006, 0.006, 0.008, 1), "Roughness": 0.52,
                                         "Specular IOR Level": 0.35})
    m["patas"] = cc.mat_simple("patas", **{"Base Color": (0.085, 0.070, 0.075, 1), "Roughness": 0.42,
                                           "Specular IOR Level": 0.6})
    m["ojo"] = cc.mat_simple("iris", **{"Base Color": (0.004, 0.003, 0.003, 1), "Roughness": 0.25})
    return m


# ------------------------------------------------------------------ construir

BATIDA = dict(e=14, b=-6, p=13, arco=0.12, torsion=14, amp=24)   # vuelo: ala media y semiamplitud de la batida


def alas_moviles(cu, p, mats, raiz, nombre):
    """Vuelo: cada ala es un objeto propio que gira en el hombro entre tres fotogramas (0, 1, 2). Con el
    desenfoque de movimiento de Cycles (obturador 2 centrado en el fotograma 1) el ala se funde en su barrido
    y cuerpo y cabeza quedan nítidos. Sin desenfoque, queda UNA ala nítida en la posición media."""
    from mathutils import Matrix
    est = {k: v for k, v in BATIDA.items() if k != "amp"}
    hd0 = cu.punto(p["hombro_t"], -p["hombro_th"] * PI)[0]
    c, T, U = cu.marco(p["hombro_t"])
    eje = np.array([c[0, 0], 0, c[0, 1]])
    hd = eje + (hd0 - eje) * 0.86
    ac = {"vuelo": cc.Acum(), "coberteras": cc.Acum()}
    for tr, V, F, uu, rn, zo in cc.ala_local(p, est, np.random.default_rng(7)):
        ac[tr].add(V, F, uu, rn, zo)
    mallas = {}
    for tr in ac:
        ob = ac[tr].objeto("tmp-" + tr)
        ob.data.materials.append(mats[tr])
        mallas[tr] = ob.data
        bpy.data.objects.remove(ob)
    sc = bpy.context.scene
    for lado, sg in (("d", 1.0), ("i", -1.0)):
        esp = bpy.data.objects.new(f"{nombre}-espejo_{lado}", None)
        sc.collection.objects.link(esp)
        esp.parent = raiz
        esp.scale = (1.0, sg, 1.0)
        for tr, me in mallas.items():
            ob = bpy.data.objects.new(f"{nombre}-ala_{lado}-{tr}", me)
            sc.collection.objects.link(ob)
            ob.parent = esp
            ob.rotation_mode = "QUATERNION"
            previo = None
            for fr, k in ((0, -1), (1, 0), (2, 1)):
                e = est["e"] + k * BATIDA["amp"]
                M = Matrix(cc.matriz_ala(hd, dict(est, e=e, p=est["p"] + 0.25 * (e - est["e"]))).tolist())
                q = M.to_quaternion()
                if previo is not None and q.dot(previo) < 0:
                    q.negate()
                previo = q.copy()
                ob.location = M.translation
                ob.rotation_quaternion = q
                ob.keyframe_insert("location", frame=fr)
                ob.keyframe_insert("rotation_quaternion", frame=fr)
    sc.frame_set(1)
    return est


def construir(estado="reposo", material="optico", nombre="colibri", semilla=3, p=None, mats=None):
    """Devuelve (raíz, info). raíz es un vacío en el origen, padre de todas las piezas: muévelo o gíralo.
    En `vuelo` las alas son objetos animados (ver alas_moviles); activa el desenfoque con desenfoque()."""
    p = p or parametros(estado)
    mats = mats or materiales(material)
    rng = np.random.default_rng(semilla)
    cu = Cuerpo(p)
    A = {t: cc.Acum() for t in cc.TRACTOS}
    A["patas"] = cc.Acum()
    A["manguito"] = cc.Acum()
    raiz = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(raiz)
    piel = cu.malla()
    piel.name = nombre + "-piel"
    piel.data.materials.append(mats["cuerpo"])
    objs = [piel]
    pico(cu, p, A)
    oc, on = ojos(cu, p, A)
    if estado == "vuelo":
        p["alas"] = [alas_moviles(cu, p, mats, raiz, nombre)]
    else:
        cc.alas(cu, p, A, rng)
    Ac = {"vuelo": cc.Acum()}                  # la cola, objeto aparte: admite luces enlazadas solo a ella
    cc.cola(cu, p, Ac, rng)
    patas(cu, p, A)
    info = {}
    for ac, nom, mk in ((A["patas"], "patas", "patas"), (Ac["vuelo"], "cola", "vuelo"),
                        (A["manguito"], "manguito", "cuerpo")):
        ob = ac.objeto(f"{nombre}-{nom}")
        ob.data.materials.append(mats[mk])
        objs.append(ob)
    for t in cc.TRACTOS:
        ob = A[t].objeto(f"{nombre}-{t}")
        if ob is not None:
            ob.data.materials.append(mats.get(t, mats["cuerpo"]))
            objs.append(ob)
            info[t + "_caras"] = len(ob.data.polygons)
    reg, nfilas = filas_cuerpo(cu, p, oc, np.random.default_rng(semilla + 1), plumon="plumon" in mats)
    reg["contorno"] += raiz_ala(cu, p, np.random.default_rng(semilla + 2))
    fc, fg = frente_pico(cu, p, np.random.default_rng(semilla + 4))
    reg["contorno"] += fc
    reg["gorguera"] += fg
    reg["contorno"] += anillo_ojo(cu, p, oc, on, np.random.default_rng(semilla + 5))
    moldes = _moldes()
    for tr, mat in (("contorno", mats["contorno"]), ("gorguera", mats["gorguera_b"]), ("plumon", mats.get("plumon"))):
        if mat is None:
            continue
        ob = emplumar(f"{nombre}-plumaje-{tr}", reg[tr], moldes, mat)
        if ob is not None:
            objs.append(ob)
            info["plumas_" + tr] = len(reg[tr])
            info["triangulos_" + tr] = int(sum(len(q.vertices) - 2 for q in ob.data.polygons))
    for mo in moldes:
        me = mo.data
        bpy.data.objects.remove(mo)
        bpy.data.meshes.remove(me)
    info["filas_cuerpo"] = nfilas
    raiz["ojos"] = [float(x) for O, N in zip(oc, on) for x in (*O, *N)]    # centros y normales, para brillo_ojos
    for o in objs:
        o.parent = raiz
    return raiz, info


# ------------------------------------------------------------------ escena y vistas (uso como script)

NOCHE = (0.0026, 0.0048, 0.018)
ROSA = (1.0, 0.68, 0.66)
VISTAS = {
    "trescuartos": dict(estado="reposo", rx=0, rz=-34, k=1.16, el=3, lente=85, alto=0.30, expo=0.28),
    "vuelo": dict(estado="vuelo", rx=0, rz=-28, sobre=(0.50, 1.30, 0.0, 0.04), el=4, lente=85, alto=0.35, expo=0.28),
    "frontal": dict(estado="extendido", rx=0, rz=-90, k=1.10, el=0, lente=85, alto=0.6, expo=0.6),
    "dorsal": dict(estado="plano", rx=90, rz=0, k=1.10, el=0, lente=85, alto=0.6, expo=0.6),
    "perfil": dict(estado="reposo", rx=0, rz=0, k=1.10, el=0, lente=85, alto=0.55, expo=0.6),
    "trasera": dict(estado="reposo", rx=0, rz=146, k=1.10, el=8, lente=85, alto=0.5, expo=0.6),
    "cabeza": dict(estado="reposo", rx=0, rz=-38, sobre=(0.87, 0.40, 0.085, -0.025), el=3, lente=110, alto=0.35, dof=11),
    "frente": dict(estado="reposo", rx=0, rz=-90, sobre=(0.80, 0.30, 0.0, 0.0), el=7, lente=110, alto=0.35, expo=0.28,
                   borde=8, frente=26),
    "trescuartos_frontal": dict(estado="reposo", rx=0, rz=-55, sobre=(0.86, 0.36, 0.03, -0.02), el=4, lente=110,
                                alto=0.35, expo=0.28, borde=45, frente=16),
    "materiales": dict(estado="reposo", rx=0, rz=-36, sobre=(0.66, 0.30, -0.045, -0.03), el=3, lente=110, alto=0.40),
    "abajo": dict(estado="reposo", rx=0, rz=-34, sobre=(0.50, 0.42, 0.0, 0.0), el=-38, lente=110, alto=-0.5),
}


def escena(res, muestras):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = muestras
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.max_bounces = 8
    sc.cycles.transparent_max_bounces = 24
    sc.cycles.transmission_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:  # noqa: BLE001
        print("AVISO denoiser:", e)
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 4
    cc.mundo(NOCHE, 1.0)
    return sc


def luces(cen, alto, borde=75.0, principal=44.0, raiz=None, cam=None, mira=None, filo=1.0, frente=0.0):
    """Luz de la lámina: principal lateral neutra, contraluz rosado, relleno frío. Con `raiz`, además, luces
    enlazadas SOLO a alas y cola (light linking): filo rosado desde atrás y un toque frío para la cola, que
    no tocan cuerpo ni coronilla. Con `cam`, un punto pequeño junto a la cámara, visible solo en reflejos:
    el brillo del ojo."""
    c = np.array([cen[0], 0.0, cen[2]])
    k = 1.3
    ls = [
        cc.area("principal", c + np.array([-1.25, -1.0, alto]) * k, c, principal * k * k, 0.9 * k, (1.0, 0.97, 0.94)),
        cc.area("borde", c + np.array([1.0, 1.5, 0.18]) * k, c, borde * k * k, 0.5 * k, ROSA),
        cc.area("relleno", c + np.array([0.6, -1.4, -0.9]) * k, c, 12 * k * k, 1.6 * k, (0.45, 0.6, 1.0)),
    ]
    if raiz is not None:
        rec = [o for o in raiz.children_recursive
               if o.name.split("-")[-1] in ("vuelo", "coberteras", "vuelo_f", "coberteras_f")]
        col = bpy.data.collections.new("solo_alas")
        for o in rec:
            col.objects.link(o)
        colc = bpy.data.collections.new("solo_cola")
        for o in raiz.children_recursive:
            if o.name.split("-")[-1] == "cola":
                colc.objects.link(o)
        solo = [
            cc.area("filo_alas", c + np.array([0.35, 1.6, 0.95]) * k, c + np.array([-0.1, 0, 0.25]), 45 * filo * k * k,
                    0.5 * k, ROSA),
            cc.area("filo_cola", c + np.array([-1.2, 1.4, -0.15]) * k, c + np.array([-0.3, 0, -0.3]), 200 * filo * k * k,
                    0.5 * k, ROSA),
            cc.area("toque_cola", c + np.array([-1.3, -0.9, -0.8]) * k, c + np.array([-0.3, 0, -0.3]), 24 * filo * k * k,
                    0.9 * k, (0.55, 0.6, 1.0)),
        ]
        solo[0].light_linking.receiver_collection = col
        solo[1].light_linking.receiver_collection = colc
        solo[2].light_linking.receiver_collection = colc
        ls += solo
    if frente:
        # de cara a la cámara: luz suave frontal alta (rostro) y relleno bajo (garganta y babero)
        ls.append(cc.area("frente", c + np.array([-0.35, -1.7, 0.75]) * k, c, frente * k * k, 1.1 * k, (0.50, 0.66, 1.0)))
        ls.append(cc.area("babero", c + np.array([0.05, -1.2, -1.3]) * k, c, 1.1 * frente * k * k, 1.2 * k,
                          (0.62, 0.82, 1.0)))
    if cam is not None:
        ls += brillo_ojos(raiz, cam, mira if mira is not None else c)
    return ls


def brillo_ojos(raiz, cam, mira):
    """Punto de luz nítido en cada ojo visible, sea cual sea el encuadre: una luz pequeña por ojo, colocada
    donde la esfera la refleja hacia la cámara y enlazada solo a los ojos (ni ilumina ni sombrea lo demás)."""
    from mathutils import Vector
    pc = np.array(cam.location)
    ojos_ob = [o for o in raiz.children_recursive if o.name.split("-")[-1] in ("ojo", "cornea")] if raiz else []
    datos = list(raiz.get("ojos", [])) if raiz is not None else []
    if not ojos_ob or not datos:
        o = cc.area("ojo", pc + np.array([-0.30, 0.0, 0.34]), mira, 10, 0.05, (1.0, 0.98, 0.95))
        o.visible_diffuse = False
        return [o]
    col = bpy.data.collections.new("solo_ojos")
    for o in ojos_ob:
        col.objects.link(o)
    R = raiz.rotation_euler.to_matrix()
    out = []
    for i in range(0, len(datos), 6):
        O = np.array(R @ Vector(datos[i:i + 3]))
        N = np.array(R @ Vector(datos[i + 3:i + 6]))
        Vc = cc.unit(pc - O)
        if float(N.dot(Vc)) < -0.15:
            continue                                  # ojo del lado oculto
        H = cc.unit(N + 0.95 * Vc + np.array([0.0, 0.0, 0.30]))      # punto del ojo, alto y hacia la cámara
        Ld = 2 * float(H.dot(Vc)) * H - Vc
        o = cc.area(f"ojo_{i // 6}", O + Ld * 1.5, O, 10, 0.05, (1.0, 0.98, 0.95))
        o.visible_diffuse = False
        o.light_linking.receiver_collection = col
        o.light_linking.blocker_collection = col
        out.append(o)
    return out


def desenfoque(obturador=2.0):
    """Desenfoque de movimiento real: el obturador abarca los tres fotogramas de la batida, centrado en el 1."""
    sc = bpy.context.scene
    sc.render.use_motion_blur = obturador > 0
    sc.render.motion_blur_shutter = max(obturador, 0.01)
    for due in (sc.render, sc.cycles):
        if hasattr(due, "motion_blur_position"):
            due.motion_blur_position = "CENTER"
    sc.frame_set(1)


def fotografiar(vista, material="optico", res=(640, 480), muestras=64, out=None, rotulo=False, blend=None,
                estado=None):
    V = VISTAS[vista]
    escena(res, muestras)
    raiz, info = construir(estado or V["estado"], material)
    if (estado or V["estado"]) == "vuelo":
        desenfoque(V.get("obturador", 2.0))
    raiz.rotation_euler = (rad(V["rx"]), 0, rad(V["rz"]))
    print("INFO", json.dumps(info))
    cen, _F, (lo, hi) = cc.encuadre(raiz)
    prof = 0.0
    p = parametros(estado or V["estado"])
    if "sobre" in V:
        t, F, dx, dz = V["sobre"]
        c = Cuerpo(p).c(t)[0]
        rz = rad(V["rz"])
        m = (c[0] * math.cos(rz) + dx, 0.0, c[1] + dz)
        prof = c[0] * math.sin(rz)
    else:
        F = max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * V["k"]
        m = cen
    d = F * V["lente"] / 36 + 0.6
    lente = V["lente"] * d / (d - 0.6)
    e = rad(V["el"])
    cam = cc.camara((m[0], m[1] - d * math.cos(e), m[2] + d * math.sin(e)), m, lente=lente)
    if V.get("dof"):
        cam.data.dof.use_dof = True
        cam.data.dof.focus_distance = d + prof - 0.05
        cam.data.dof.aperture_fstop = V["dof"]
    luces(cen, V["alto"], borde=V.get("borde", 75.0), raiz=raiz, cam=cam, mira=m, filo=V.get("filo", 1.0),
          frente=V.get("frente", 0.0))
    bpy.context.scene.view_settings.exposure = V.get("expo", 0.0)
    if rotulo:
        cc.rotulo(cam, ca.ROTULO_MAT[material], alto=0.075)
    if blend:
        bpy.ops.wm.save_as_mainfile(filepath=blend)
        print("BLEND", blend, os.path.getsize(blend), "bytes")
    if out:
        sc = bpy.context.scene
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print("RENDER", out, os.path.getsize(out), "bytes")
    return raiz, info


if __name__ == "__main__":
    B = dict(vista="trescuartos", material="optico", res="640x480", spp="64", out="", rotulo="0", blend="", estado="")
    for a in sys.argv[sys.argv.index("--") + 1:]:
        k, v = a.split("=", 1)
        B[k] = v
    os.makedirs(AQUI + "/salida", exist_ok=True)
    fotografiar(B["vista"], B["material"], tuple(int(x) for x in B["res"].split("x")), int(B["spp"]),
                B["out"] or None, B["rotulo"] == "1", B["blend"] or None, B["estado"] or None)
