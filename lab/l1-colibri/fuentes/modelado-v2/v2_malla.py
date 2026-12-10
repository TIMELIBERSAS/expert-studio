# Colibrí V2 (ES-0019): jaula de control de cuadriláteros + subdivisión Catmull-Clark.
#   cuerpo  = pico + cabeza + tronco, que se bifurca en tentáculo (vientre) y cola (lomo); la cola en dos plumas
#   ala_izq / ala_der = lente cerrada con la raíz enterrada en el lomo
# Coordenadas internas: (x, y) del SVG del isotipo y «lat» (profundidad), en unidades del viewBox.
# La pose de reposo conserva el perfil: todo lo que da volumen se desplaza en «lat».
import math
import sys

sys.path.insert(0, "/work")
import numpy as np
import colibri_geo as G
import colibri_malla as M1

S, CX, CY = M1.S, M1.CX, M1.CY
KT = 20                         # vértices por anillo del tronco (hijos: 12; plumas de la cola: 8)
EST_TRONCO = [1.5, 4.2, 6.3, 7.3, 8.3, 9.4, 10.4, 11.4, 12.4, 13.3, 14.3, 15.4, 16.5, 17.6, 18.7]   # 9.4-13.3: cuello
EST_TENT = [20, 21.5, 23, 24.5, 26, 27.5, 29, 30.5, 32, 33.5, 35, 36.4, 37.8, 39.2]
I_HORQ = 18.7                   # estación (índice de espina, 0..40) del anillo donde se bifurca
PUENTE = (276.0, 266.0)         # entrepierna tentáculo-cola
# Lomo (contorno dorsal del tronco bajo la raíz de las alas) y anchos laterales, por estación
K_D = [12, 13.2, 14.3, 15.4, 16.5, 17.6, 18.7]
P_D = [None, (258, 200), (256, 208), (249, 221), (243, 234), (239, 246), (236, 256)]
W_V = [32, 34, 36, 35, 31, 27, 23]
G_H = [0, 0, 0, 0, 0.08, 0.25, 0.5]
LAT_TENT = 40.0                 # deriva lateral del tentáculo en la punta (se enrosca en profundidad)
# Cola: pares (borde exterior, borde interior) leídos del contorno del isotipo
COLA = [((228, 254.5), (268, 264.5)), ((206, 260), (250, 277.5)), ((186, 270), (230, 289.5)),
        ((168, 283), (212, 302)), ((152, 303), (197.7, 316))]
PUENTE_COLA = (176.5, 319.5)
PLUMA_EXT = [((144, 324), (170, 327.5)), ((139.5, 341), (162, 341)), ((134, 359), (153.5, 357.5)),
             ((124, 378), (143, 378.5)), ((109, 395), (127, 397))]
PUNTA_EXT = (97.5, 406.4)
PLUMA_INT = [((174.5, 323.5), (192.5, 323)), ((166.5, 338), (185, 337.5)), ((158.5, 356), (176.6, 356)),
             ((149, 378), (166, 376.5)), ((137.5, 395), (149, 393.5))]
PUNTA_INT = (130.5, 404)
LAT_COLA, LAT_EXT, LAT_INT = -10.0, -44.0, 22.0
# Alas
DIEDRO = 28.0                   # apertura de reposo respecto al plano medio (grados)
ABANICO = 12.0                 # diferencia de apertura entre la pluma de ataque y la de salida (grados)
Y_IN = 16.0                   # separación lateral de la raíz del ala: sale por el hombro, no por el espinazo
# filas del ala como fracción del tramo de raíz y del tramo de pluma: densas donde el ala sale del cuerpo y se dobla
FR_RAIZ = [0.0, 0.27, 0.42, 0.57, 0.76, 1.0]
FR_PLUMA = [0.0, 0.22, 0.45, 0.68, 0.87, 1.0]
TAU = FR_RAIZ + [1.0 + f for f in FR_PLUMA[1:]]
M_ALA = 2
H_RAIZ, H_PLUMA = 3.8, 4.0      # raíz delgada: una lente gruesa no puede doblarse sin aplastar su cara interior
HOMBRO = M1.HOMBRO
DS = (M1.PUNTA_ALA - HOMBRO) / np.linalg.norm(M1.PUNTA_ALA - HOMBRO)
CUERDA = np.array([-DS[1], DS[0]])     # dirección de la bisagra del ala: la cuerda de la raíz, en el plano de perfil
S0_ALA, L_ALA = 22.0, 48.0      # zona que se dobla al batir, a lo largo de la envergadura: de S0 a S0 + L
S_BIS, ETA_BIS = 46.0, 3.0      # la bisagra va en el centro de esa zona, 3 u por debajo de la hoja
# cuello en dos articulaciones (cuello y cabeza), hacia la garganta: (estación, fracción desde el vientre)
ART_CUELLO, ART_CABEZA = (12.4, 0.45), (9.0, 0.4)
POSE0 = dict(aleteo=0.0, curva=0.0, lado=0.0, cabeceo=0.0, cabeza=0.0, giro=0.0, lineal=0.0)


def ss(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def rotar(X, piv, eje, ang):
    """Gira cada punto de X (N,3) el ángulo ang[i] (rad) alrededor del eje que pasa por piv."""
    eje = np.asarray(eje, float) / np.linalg.norm(eje)
    d = X - np.asarray(piv, float)
    c, s = np.cos(ang)[:, None], np.sin(ang)[:, None]
    return piv + d * c + np.cross(eje, d) * s + eje * (d @ eje)[:, None] * (1 - c)


class Espina:
    """Secciones del cuerpo (dorso a, vientre b) a índice fraccionario 0..40."""

    def __init__(self, D, fino=160):
        P2 = D["P2"]
        it = G.cerca(P2, M1.PUNTA_TENT)
        a, b, obl = G.espina(G.cadena(P2, 0, it, 1), G.cadena(P2, 0, it, -1), fino)
        c = (a + b) / 2
        j0 = G.cerca(c, M1.T_TENT)
        wd = np.hypot(*(a - b).T)
        k = max(1, int(round(12.0 / (G.largo(c) / fino))))
        wm = np.array([wd[max(0, j - k):j + k + 1].min() for j in range(fino + 1)])
        wm = np.minimum(G.suavizar(wm, 4), wd)
        # el tubo sigue los valles del festón más un 35 % de la cresta: las ventosas van hundidas, no en el borde
        wb = wd + 0.65 * (wm - wd) * np.clip((np.arange(fino + 1) - j0) / 8.0, 0, 1)
        b = a + (b - a) * (wb / np.maximum(wd, 1e-9))[:, None]
        self.a, self.b, self.f, self.obl = G.suavizar(a, 2), G.suavizar(b, 2), fino / 40.0, obl
        self.a[[0, -1]], self.b[[0, -1]] = a[[0, -1]], b[[0, -1]]

    def _en(self, M, i):
        x = np.arange(len(M)) / self.f
        return np.array([np.interp(i, x, M[:, 0]), np.interp(i, x, M[:, 1])])

    def ab(self, i):
        return self._en(self.a, i), self._en(self.b, i)


class Jaula:
    def __init__(self):
        self.X, self.F, self.UV, self.isla, self.parte, self.t = [], [], [], [], [], []

    def v(self, p, parte, t):
        self.X.append((float(p[0]), float(p[1]), float(p[2])))
        self.parte.append(parte)
        self.t.append(float(t))
        return len(self.X) - 1

    def cara(self, ids, uvs, isla):
        self.F.append(list(ids))
        self.UV.append([(float(u), float(w)) for u, w in uvs])
        self.isla.append(isla)

    def tubo(self, anillos, isla, desfase=0, punta0=None, punta1=None):
        """Cuadriláteros entre anillos consecutivos, con UV de cilindro (u a lo largo, v alrededor)."""
        X = np.array(self.X)
        K = len(anillos[0])
        cen = [X[a].mean(0) for a in anillos]
        per = float(np.mean([sum(np.linalg.norm(X[a[i]] - X[a[(i + 1) % K]]) for i in range(K))
                             for a in anillos[1:]]))
        us = np.r_[0.0, np.cumsum([np.linalg.norm(cen[r + 1] - cen[r]) for r in range(len(anillos) - 1)])]
        q = per / K
        for r in range(len(anillos) - 1):
            for i in range(K):
                i2, w = (i + 1) % K, (i - desfase) % K
                self.cara([anillos[r][i], anillos[r + 1][i], anillos[r + 1][i2], anillos[r][i2]],
                          [(us[r], w * q), (us[r + 1], w * q), (us[r + 1], (w + 1) * q), (us[r], (w + 1) * q)], isla)
        for punta, r, sg in ((punta0, 0, -1), (punta1, len(anillos) - 1, 1)):
            if punta is None:
                continue
            ue = us[r] + sg * float(np.linalg.norm(X[punta] - cen[r]))
            for i in range(K):
                i2, w = (i + 1) % K, (i - desfase) % K
                self.cara([anillos[r][i], punta, anillos[r][i2]],
                          [(us[r], w * q), (ue, (w + .5) * q), (us[r], (w + 1) * q)], isla)


def _anillo_simple(c, u, W, lat, K, fase):
    f = 2 * math.pi * (np.arange(K) - fase) / K
    return np.c_[c[0] + np.cos(f) * u[0], c[1] + np.cos(f) * u[1], lat + W * np.sin(f)]


def jaula_cuerpo(D, E):
    """Jaula de reposo del cuerpo. Devuelve (Jaula, datos) con los datos que necesitan poses y ventosas."""
    J = Jaula()
    pico, _ = E.ab(0)
    p0 = J.v((pico[0], pico[1], 0), 0, 0)
    tronco = []
    for i in EST_TRONCO:
        a, b = E.ab(i)
        c, u = (a + b) / 2, (a - b) / 2
        nu = float(np.hypot(*u))
        kl = float(np.interp(i, [0, 6, 9, 14], [1.0, 1.0, 0.86, 0.86]))
        simple = _anillo_simple(c, u, kl * nu, 0.0, KT, 0)
        tau = float(ss((i - 12.0) / 2.3))
        if tau > 0:
            d = a if i <= 12 else np.array([np.interp(i, K_D[1:], [p[k] for p in P_D[1:]]) for k in (0, 1)])
            if i < 13.2:
                d = a + (np.array(P_D[1]) - a) * (i - 12) / 1.2
            # sección única y convexa del lomo (d) al vientre (b) pasando por la costura (a); solo al
            # acercarse a la horquilla se estrecha en la costura (g) para abrir la entrepierna sin escalón
            wv, g = float(np.interp(i, K_D, W_V)), float(np.interp(i, K_D, G_H))
            hq = float(ss((i - 16.5) / 2.2))      # 0: elipse recta lomo-vientre; 1: pasa por la costura (horquilla)
            comp = np.zeros((KT, 3))
            for k in range(KT):
                kk = k if k <= KT // 2 else KT - k
                sg = 1.0 if k <= KT // 2 else -1.0
                if kk >= 5:
                    p = a + (b - a) * math.sin(math.pi * (kk - 5) / 10)
                else:
                    p = d + (a - d) * (1 - math.cos(math.pi * kk / 10))
                p = (1 - hq) * ((d + b) / 2 + math.cos(math.pi * kk / 10) * (d - b) / 2) + hq * p
                la = wv * math.sin(math.pi * kk / 10) ** 0.75 * (1 - g * math.exp(-((kk - 5) / 1.6) ** 2))
                comp[k] = (p[0], p[1], sg * la)
            simple = (1 - tau) * simple + tau * comp
        tronco.append([J.v(p, 0, i) for p in simple])
    J.tubo(tronco, "tronco", desfase=KT // 2, punta0=p0)
    horq = tronco[-1]

    # tentáculo: mitad ventral del anillo de la horquilla + puente
    pm = J.v((PUENTE[0], PUENTE[1], 0), 0, I_HORQ)
    tent = [horq[5:16] + [pm]]
    lat_t = lambda i: LAT_TENT * ((i - I_HORQ) / (40 - I_HORQ)) ** 1.8
    for i in EST_TENT:
        a, b = E.ab(i)
        c, u = (a + b) / 2, (a - b) / 2
        tent.append([J.v(p, 1, i) for p in _anillo_simple(c, u, 0.97 * float(np.hypot(*u)), lat_t(i), 12, 11)])
    a, _ = E.ab(40)
    pt = J.v((a[0], a[1], lat_t(40)), 1, 40)
    J.tubo(tent, "tentaculo", desfase=0, punta1=pt)

    # cola: mitad dorsal + puente; después se parte en dos plumas
    cola = [horq[15:] + horq[:6] + [pm]]
    for r, (ext, inn) in enumerate(COLA):
        ext, inn = np.array(ext, float), np.array(inn, float)
        u = (ext - inn) / 2
        cola.append([J.v(p, 2, r) for p in _anillo_simple((ext + inn) / 2, u, 0.55 * float(np.hypot(*u)),
                                                           LAT_COLA * (r + 1) / len(COLA), 12, 5)])
    J.tubo(cola, "cola", desfase=0)
    ult = cola[-1]
    pc = J.v((PUENTE_COLA[0], PUENTE_COLA[1], LAT_COLA), 2, len(COLA))
    for nom, ids, pares, punta, lat1, fase, parte in (
            ("pluma_ext", ult[2:9] + [pc], PLUMA_EXT, PUNTA_EXT, LAT_EXT, 3, 3),
            ("pluma_int", ult[8:] + ult[:3] + [pc], PLUMA_INT, PUNTA_INT, LAT_INT, 7, 4)):
        an = [ids]
        for r, (p1, p2) in enumerate(pares):
            p1, p2 = np.array(p1, float), np.array(p2, float)
            u = (p1 - p2) / 2
            la = LAT_COLA + (lat1 - LAT_COLA) * (r + 1) / (len(pares) + 1)
            an.append([J.v(p, parte, r) for p in _anillo_simple((p1 + p2) / 2, u, 0.5 * float(np.hypot(*u)), la, 8, fase)])
        pp = J.v((punta[0], punta[1], lat1), parte, len(pares))
        J.tubo(an, nom, desfase=0, punta1=pp)

    # ventosas: dos filas en la cara ventral del tentáculo, donde las dibuja el isotipo
    ii = np.linspace(20.5, 39.3, 400)
    cen = np.array([sum(E.ab(i)) / 2 for i in ii])
    anc = []
    for q, r in D["vent"]:
        i = float(ii[int(np.argmin(np.hypot(*(cen - q).T)))])
        a, b = E.ab(i)
        c, u = (a + b) / 2, (a - b) / 2
        nu = float(np.hypot(*u))
        W = 0.97 * nu
        for lado in (1, -1):
            f = math.pi - lado * 0.85
            p = np.array([c[0] + math.cos(f) * u[0], c[1] + math.cos(f) * u[1], lat_t(i) + W * math.sin(f)])
            n = np.array([math.cos(f) * u[0] / nu ** 2, math.cos(f) * u[1] / nu ** 2, math.sin(f) / W])
            anc.append(dict(p=p, n=n / np.linalg.norm(n), r=max(float(r), 3.0) * 0.95, t=i, lado=lado))
    cu = lambda i: (lambda a, b: ((a + b) / 2, (a - b) / 2))(*E.ab(i))
    return J, dict(anclas=anc, lat_t=lat_t, cu=cu, art_cuello=articulacion(E, ART_CUELLO),
                   art_cabeza=articulacion(E, ART_CABEZA))


def muestrear(P, fr):
    """Puntos de la polilínea P a las fracciones fr de su longitud."""
    P = np.asarray(P, float)
    L = np.r_[0.0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    t = np.asarray(fr, float) * L[-1]
    return np.c_[np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])]


def jaula_ala(D, lado):
    """Ala como lente cerrada: dos hojas (arriba, abajo) que comparten el borde. lado=+1 izquierda (+lat)."""
    m = M_ALA
    idx, V, info, F = {}, [], [], []

    def vid(p, i, c):
        k = (round(float(p[0]), 2), round(float(p[1]), 2))
        if k not in idx:
            idx[k] = len(V)
            V.append((float(p[0]), float(p[1])))
            info.append((i, c))
        return idx[k]

    for q, (A, B) in enumerate(M1.tiras_ala(D)):
        a = np.vstack([muestrear(A[0], FR_RAIZ), muestrear(A[1], FR_PLUMA)[1:]])
        b = np.vstack([muestrear(B[0], FR_RAIZ), muestrear(B[1], FR_PLUMA)[1:]])
        g = [[vid(a[i] + (b[i] - a[i]) * j / m, i, (q + j / m) / 3.0) for j in range(m + 1)] for i in range(len(a))]
        for i in range(len(a) - 1):
            for j in range(m):
                f = list(dict.fromkeys([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]))
                if len(f) >= 3:
                    F.append(f)
    V, info = np.array(V), np.array(info)
    cuenta = {}
    for f in F:
        for x, y in zip(f, f[1:] + f[:1]):
            cuenta[(min(x, y), max(x, y))] = cuenta.get((min(x, y), max(x, y)), 0) + 1
    borde = np.zeros(len(V), bool)
    for (x, y), n in cuenta.items():
        if n == 1:
            borde[[x, y]] = True
    tau, c = np.array(TAU)[info[:, 0].astype(int)], info[:, 1]     # tau: 0..1 raíz, 1..2 pluma
    perfil = np.sqrt(np.clip(c, 0, 1)) * (1 - c) / 0.385           # borde de ataque grueso, salida fina
    costura = (np.abs(c * 3 - np.round(c * 3)) < 1e-6) & ~borde              # líneas compartidas entre plumas
    perfil = np.where(costura, perfil * np.clip(1 - tau, 0, 1) ** 0.7, perfil)   # membrana hacia la muesca
    g = ss((tau - 0.67) / 0.67)
    conic = 1 - 0.55 * tau / 2.0
    h = np.where(borde, 0.0, ((1 - g) * H_RAIZ * perfil + g * H_PLUMA) * conic)
    s = np.clip((V - HOMBRO) @ DS, 0, None)
    # abanico: la pluma de ataque abre más que la de salida, para que de frente no sea una sola línea
    tg = np.tan(np.radians(DIEDRO + ABANICO * (0.4 - c) * ss((s - 10.0) / 50.0)))
    lat = Y_IN + tg * s + 0.0002 * s * s
    pend = tg + 0.0004 * s
    cs, sn = 1 / np.sqrt(1 + pend ** 2), pend / np.sqrt(1 + pend ** 2)
    J = Jaula()
    n = len(V)
    inf = np.where(borde, np.arange(n), n + np.cumsum(~borde) - 1)
    for cara_, hh in ((1, h), (-1, -h)):
        for i in range(n):
            if cara_ == -1 and borde[i]:
                continue
            xy = V[i] - hh[i] * sn[i] * DS
            J.v((xy[0], xy[1], lado * (lat[i] + hh[i] * cs[i])), 5, s[i])
    for f in F:
        J.cara(f, [V[i] for i in f], "arriba")
    for f in F:
        if not borde[f].all():
            J.cara([int(inf[i]) for i in reversed(f)], [V[i] for i in reversed(f)], "abajo")
    return J


def bisagra(lado, s=None):
    """Bisagra del aleteo: (punto, dirección) en coordenadas de jaula. Es paralela a la cuerda de la raíz, va en
    el centro de la zona que se dobla y por debajo de la hoja (hacia donde baja el ala)."""
    s = S_BIS if s is None else s
    tg = math.tan(math.radians(DIEDRO))
    cs = 1 / math.sqrt(1 + tg * tg)
    p = HOMBRO + s * DS - ETA_BIS * tg * cs * DS
    lat = Y_IN + tg * s + 0.0002 * s ** 2 + ETA_BIS * cs
    return np.array([p[0], p[1], lado * lat]), np.array([CUERDA[0], CUERDA[1], 0.0])


def pivote_ala(lado):
    return bisagra(lado)[0]


def envergadura_s(X):
    """Distancia de cada punto (coordenadas de jaula) a la línea de raíz, a lo largo del ala."""
    return np.clip((np.asarray(X, float)[:, :2] - HOMBRO) @ DS, 0, None)


def peso_aleteo(s):
    """Peso de prueba del ala: 0 hasta S0 (se queda con el cuerpo), 1 desde S0 + L; la bisagra queda en el medio."""
    return ss((np.asarray(s, float) - S0_ALA) / L_ALA)


def mezclar(X, R, w, pose):
    """lineal=1: mezcla lineal de posiciones, como la piel de un hueso en glTF. lineal=0 no pasa por aquí."""
    return X + np.asarray(w, float)[:, None] * (R - X)


def posar_ala(X, w, lado, pose):
    """Aleteo: giro alrededor de la bisagra; positivo = ala hacia abajo. Con lineal=1 se mezcla como un hueso
    (giro completo por el peso); con lineal=0 cada punto gira su fracción del ángulo (cadena ideal de huesos)."""
    X, w = np.array(X, float), np.asarray(w, float)
    piv, eje = bisagra(lado)
    ang = -lado * math.radians(pose["aleteo"])
    if pose.get("lineal"):
        return mezclar(X, rotar(X, piv, eje, np.full(len(X), ang)), w, pose)
    return rotar(X, piv, eje, ang * w)


def peso_cuello(parte, t):
    """Peso de prueba del cuello (arrastra la cabeza): 1 hasta la estación 9,4 y 0 desde la 16,5."""
    return np.where(np.asarray(parte) == 0, 1 - ss((np.asarray(t, float) - 9.4) / 7.1), 0.0)


def peso_cabeza(parte, t):
    """Peso de prueba de la cabeza: 1 hasta la estación 5,2 y 0 desde la 12,4."""
    return np.where(np.asarray(parte) == 0, 1 - ss((np.asarray(t, float) - 5.2) / 7.2), 0.0)


def articulacion(E, art):
    a, b = E.ab(art[0])
    p = b + art[1] * (a - b)
    return np.array([p[0], p[1], 0.0])


ARTIC = EST_TENT[1:-2]


def posar_puntos(X, wc, tt, dat, pose, wh=None):
    """Deforma puntos del cuerpo con pesos: wc = peso del cuello, wh = peso de la cabeza; tt = estación a lo largo
    del tentáculo (20 o menos = no pertenece). Cadena de articulaciones del tentáculo, de la punta a la base."""
    X, wc, tt = np.array(X, float), np.asarray(wc, float), np.asarray(tt, float)
    wh = np.zeros(len(X)) if wh is None else np.asarray(wh, float)
    g = np.array([0.5 + (q - 20) / 20.0 for q in ARTIC])
    g = g / g.sum()
    for q, gq in list(zip(ARTIC, g))[::-1]:
        c, u = dat["cu"](q)
        piv = np.array([c[0], c[1], dat["lat_t"](q)])
        w = ss((tt - (q - 0.75)) / 1.5)
        X = rotar(X, piv, (0, 0, 1), math.radians(pose["curva"]) * gq * w)
        X = rotar(X, piv, (u[0], u[1], 0), math.radians(pose["lado"]) * gq * w)
    # cabeza y después cuello (el cuello arrastra la cabeza); cabeceo y cabeza giran en el plano de perfil
    for art, w, ang, eje in ((dat["art_cabeza"], wh, pose["cabeza"], (0, 0, 1)),
                             (dat["art_cuello"], wc, pose["cabeceo"], (0, 0, 1)),
                             (dat["art_cuello"], wc, pose["giro"], (0, 1, 0))):
        if not ang:
            continue
        if pose.get("lineal"):
            X = mezclar(X, rotar(X, art, eje, np.full(len(X), math.radians(ang))), w, pose)
        else:
            X = rotar(X, art, eje, math.radians(ang) * w)
    return X


def a3(X):
    X = np.asarray(X, float)
    return np.c_[(X[:, 0] - CX) * S, X[:, 2] * S, (CY - X[:, 1]) * S]


def de3(P):
    """Inversa de a3: de la escena de Blender a (x, y, lat) del SVG."""
    P = np.asarray(P, float)
    return np.c_[P[:, 0] / S + CX, CY - P[:, 2] / S, P[:, 1] / S]


def empaquetar(jaulas, margen=0.012):
    """Atlas único: cada isla (jaula, nombre) se normaliza a su caja y se coloca por estantes en 0..1."""
    islas = {}
    for nj, J in jaulas.items():
        for fi, isla in enumerate(J.isla):
            islas.setdefault((nj, isla), []).append(fi)
    cajas = {}
    for k, fs in islas.items():
        P = np.array([uv for fi in fs for uv in jaulas[k[0]].UV[fi]])
        cajas[k] = (P.min(0), P.max(0) - P.min(0))
    orden = sorted(cajas, key=lambda k: -cajas[k][1][1])
    tot = sum((cajas[k][1][0]) * (cajas[k][1][1]) for k in orden)
    ancho = math.sqrt(tot) * 1.05
    while True:
        x = y = alto = 0.0
        pos = {}
        mg = margen * ancho
        for k in orden:
            w, h = cajas[k][1]
            if x + w + mg > ancho and x > 0:
                x, y, alto = 0.0, y + alto + mg, 0.0
            pos[k] = (x, y)
            x, alto = x + w + mg, max(alto, h)
        if y + alto <= ancho and all(cajas[k][1][0] + mg <= ancho for k in orden):
            break
        ancho *= 1.04
    for k, fs in islas.items():
        o = np.array(pos[k]) - cajas[k][0]
        J = jaulas[k[0]]
        for fi in fs:
            J.UV[fi] = [((u + o[0] + mg / 2) / ancho, (w + o[1] + mg / 2) / ancho) for u, w in J.UV[fi]]
    return ancho
