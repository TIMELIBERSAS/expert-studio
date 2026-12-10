# Construcción de las mallas del colibrí a partir del isotipo. Dos caminos:
#   A  extrusión con bisel por piezas (relleno triangulado del contorno, grosor variable)
#   B  piel sobre secciones (cuerpo+tentáculo en anillos de cuadriláteros; ala y cola en tiras)
# Coordenadas internas: (x, y) del SVG y «lat» (profundidad lateral), en unidades del viewBox.
import math
import numpy as np
import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
import colibri_geo as G

SVG = "/work/ref/logoisotipo.svg"
S = 1.0 / 400.0            # viewBox de 400 u -> 1 unidad de escena (no es escala biológica)
CX, CY = 250.0, 230.0      # centro del viewBox -> origen
K_LAT = 0.9                # grosor lateral del cuerpo respecto a su ancho de perfil
Y0_ALA = 3.5               # separación lateral de la raíz de cada ala
DIEDRO = 12.0              # apertura de reposo de las alas (grados)
T_TENT = (292.0, 272.0)    # punto del perfil donde empieza el tentáculo

# Puntos clave del trazado 1 (ala + cola), leídos del propio SVG; se ajustan al vértice más cercano.
ANCLAS = dict(R0=(275, 220.1), R1=(282, 231), R2=(282.3, 242), R3=(278.5, 253),
              t1=(73.2, 45), n1=(216.2, 211.9), t2=(78.1, 120.5), n2=(226.2, 233.8), t3=(135.6, 201.5),
              cL=(237.4, 252.9), c1=(95.7, 406.2), cn=(180.1, 315.2), c2=(126.5, 404.7))
PUNTA_TENT = (269.8, 399.6)
HOMBRO, PUNTA_ALA = np.array([279.0, 237.0]), np.array([78.0, 120.0])

LOD = {
    "heroe":  dict(n=120, K=20, ns=(6, 40), m=6, vent=(16, 4), paso=3.0),
    "movil":  dict(n=64, K=12, ns=(4, 22), m=4, vent=(10, 3), paso=6.0),
    "lejano": dict(n=32, K=8, ns=(2, 10), m=2, vent=None, paso=12.0),
}
POSE0 = dict(curva=0.0, vaiven=0.0, aleteo=0.0)


def leer():
    tz = G.trazados(SVG)
    P1 = G.aplanar(tz[0])[0]
    sub = G.aplanar(tz[1])
    P2 = sub[0]
    vent = [((s.min(0) + s.max(0)) / 2, float((s.max(0) - s.min(0)).mean() / 2))
            for s in sub[1:] if (s.max(0) - s.min(0)).max() < 20]
    I = {k: G.cerca(P1, v) for k, v in ANCLAS.items()}
    ala = G.cadena(P1, I["R3"], I["cL"], 1)
    cola = G.cadena(P1, I["cL"], I["R3"], 1)
    return dict(P1=P1, P2=P2, vent=vent, I=I, ala=ala, cola=cola)


# ---------- tiras de cuadriláteros (ala y cola de la variante B) ----------

def tiras_ala(D):
    P, I = D["P1"], D["I"]
    pt = lambda k: P[I[k]]
    lin = lambda a, b: np.array([pt(a), pt(b)])
    ch = lambda a, b, s: G.cadena(P, I[a], I[b], s)
    L1 = G.largo(lin("R1", "n1"))
    return [
        (list(G.partir(ch("R0", "t1", 1), L1)), [lin("R1", "n1"), ch("n1", "t1", -1)]),
        ([lin("R1", "n1"), ch("n1", "t2", 1)], [lin("R2", "n2"), ch("n2", "t2", -1)]),
        ([lin("R2", "n2"), ch("n2", "t3", 1)], [lin("R3", "cL"), ch("cL", "t3", -1)]),
    ]


def tiras_cola(D):
    P, I = D["P1"], D["I"]
    pt = lambda k: P[I[k]]
    ch = lambda a, b, s: G.cadena(P, I[a], I[b], s)
    M = pt("cL") + 0.6 * (pt("R3") - pt("cL"))
    eje = np.array([M, pt("cn")])
    L = G.largo(eje)
    return [
        (list(G.partir(ch("cL", "c1", 1), L)), [eje, ch("cn", "c1", -1)]),
        ([eje, ch("cn", "c2", 1)], list(G.partir(ch("R3", "c2", -1), L))),
    ]


def hoja(tiras, ns, m):
    """Tiras (A, B) de subcadenas -> rejilla 2D soldada: vértices (N,2) y caras."""
    idx, V, F = {}, [], []

    def vid(p):
        k = (round(float(p[0]), 2), round(float(p[1]), 2))
        if k not in idx:
            idx[k] = len(V)
            V.append((float(p[0]), float(p[1])))
        return idx[k]

    for A, B in tiras:
        a = np.vstack([G.remuestrear(s, n)[(1 if i else 0):] for i, (s, n) in enumerate(zip(A, ns))])
        b = np.vstack([G.remuestrear(s, n)[(1 if i else 0):] for i, (s, n) in enumerate(zip(B, ns))])
        g = [[vid(a[i] + (b[i] - a[i]) * j / m) for j in range(m + 1)] for i in range(len(a))]
        for i in range(len(a) - 1):
            for j in range(m):
                q = list(dict.fromkeys([g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]]))
                if len(q) >= 3:
                    F.append(q)
    return np.array(V), F


def relleno(poly, paso):
    """Variante A: contorno remuestreado + puntos interiores, triangulado por Delaunay restringido."""
    cer = np.vstack([poly, poly[:1]])
    cont = G.remuestrear(cer, max(12, int(G.largo(cer) / paso)))[:-1]
    lo, hi = cont.min(0), cont.max(0)
    Q = []
    for r, y in enumerate(np.arange(lo[1], hi[1], paso * 0.866)):
        for x in np.arange(lo[0] + (paso / 2 if r % 2 else 0), hi[0], paso):
            Q.append((x, y))
    Q = np.array(Q)
    Q = Q[G.dentro(Q, cont)]
    Q = Q[G.dist_poligono(Q, cont) > 0.6 * paso]
    pts = np.vstack([cont, Q])
    nc = len(cont)
    r = delaunay_2d_cdt([Vector(p) for p in pts], [(i, (i + 1) % nc) for i in range(nc)], [], 0, 1e-5)
    V = np.array([tuple(v) for v in r[0]])
    cen = np.array([V[list(f)].mean(0) for f in r[2]])
    ok = G.dentro(cen, cont)
    return V, [list(f) for f, k in zip(r[2], ok) if k]


def altura(V, poly, R, H, e=0.0):
    d = G.dist_poligono(V, poly)
    return e + H * np.sqrt(np.clip(1 - (1 - np.minimum(d, R) / R) ** 2, 0, 1))


def inflar(V, F, h, e):
    """Lámina 2D -> volumen cerrado: cara superior (+h), inferior (-h) y borde.

    e == 0: el borde se suelda (filo). e > 0: el borde conserva grosor y se cierra con una pared.
    """
    cuenta = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            cuenta[(min(a, b), max(a, b))] = cuenta.get((min(a, b), max(a, b)), 0) + 1
    arb = [(a, b) for f in F for a, b in zip(f, f[1:] + f[:1]) if cuenta[(min(a, b), max(a, b))] == 1]
    borde = np.zeros(len(V), bool)
    borde[[a for a, _ in arb]] = True
    n = len(V)
    if e > 0:
        X = np.vstack([np.c_[V, h], np.c_[V, -h]])
        C = [list(f) for f in F] + [[i + n for i in reversed(f)] for f in F]
        C += [[b, a, a + n, b + n] for a, b in arb]
        return X, C
    inf = np.where(borde, np.arange(n), n + np.cumsum(~borde) - 1)
    hh = np.where(borde, 0.0, h)
    X = np.vstack([np.c_[V, hh], np.c_[V[~borde], -hh[~borde]]])
    C = [list(f) for f in F] + [[int(inf[i]) for i in reversed(f)] for f in F if not borde[f].all()]
    return X, C


# ---------- cuerpo + tentáculo (variante B) ----------

def secciones(D, n):
    P2 = D["P2"]
    it = G.cerca(P2, PUNTA_TENT)
    a, b, obl = G.espina(G.cadena(P2, 0, it, 1), G.cadena(P2, 0, it, -1), n)
    j0 = G.cerca((a + b) / 2, T_TENT)
    # El borde festoneado del isotipo solo debe abultar la cara ventral: el tubo sigue la envolvente
    # de los valles y el festón queda aparte (ex), para que el tentáculo no parezca anillado.
    wd = np.hypot(*(a - b).T)
    k = max(1, int(round(12.0 / (G.largo((a + b) / 2) / n))))
    wm = np.array([wd[max(0, j - k):j + k + 1].min() for j in range(n + 1)])
    wm = np.minimum(G.suavizar(wm, 2), wd)
    wb = wd + (wm - wd) * np.clip((np.arange(n + 1) - j0) / 4.0, 0, 1)
    b = a + (b - a) * (wb / np.maximum(wd, 1e-9))[:, None]
    return dict(c=(a + b) / 2, u=G.suavizar((a - b) / 2, 1), ex=wd - wb, lat=np.zeros(n + 1), j0=j0,
                oblicuidad=round(obl, 1))


def posar_cuerpo(E, pose):
    """Enrosca o desenrosca el tentáculo (curva, grados) y lo mece lateralmente (vaiven, unidades)."""
    c, u, j0 = E["c"].copy(), E["u"].copy(), E["j0"]
    n = len(c) - 1
    lat = np.zeros(n + 1)
    for j in range(j0 + 1, n + 1):
        f = (j - j0) / (n - j0)
        al = math.radians(pose["curva"]) * f
        R = np.array([[math.cos(al), -math.sin(al)], [math.sin(al), math.cos(al)]])
        c[j] = c[j - 1] + R @ (E["c"][j] - E["c"][j - 1])
        u[j] = R @ E["u"][j]
        lat[j] = pose["vaiven"] * f ** 1.5 * math.sin(2 * math.pi * 1.25 * f)
    return dict(E, c=c, u=u, lat=lat)


def cuerpo(E, K):
    c, u, lat = E["c"], E["u"], E["lat"]
    n = len(c) - 1
    w = K_LAT * np.hypot(*u.T)
    X = [(c[0][0], c[0][1], lat[0])]
    for j in range(1, n):
        for k in range(K):
            f = 2 * math.pi * k / K
            p = c[j] + (math.cos(f) - E["ex"][j] * max(0.0, -math.cos(f)) ** 3 / (w[j] / K_LAT + 1e-9)) * u[j]
            X.append((p[0], p[1], lat[j] + math.sin(f) * w[j]))
    X.append((c[n][0], c[n][1], lat[n]))
    v = lambda j, k: 1 + (j - 1) * K + k % K
    C, UV = [], []
    for k in range(K):
        C.append([0, v(1, k), v(1, k + 1)])
        UV.append([(0, (k + .5) / K), (1 / n, k / K), (1 / n, (k + 1) / K)])
        C.append([len(X) - 1, v(n - 1, k + 1), v(n - 1, k)])
        UV.append([(1, (k + .5) / K), ((n - 1) / n, (k + 1) / K), ((n - 1) / n, k / K)])
    for j in range(1, n - 1):
        for k in range(K):
            C.append([v(j, k), v(j + 1, k), v(j + 1, k + 1), v(j, k + 1)])
            UV.append([(j / n, k / K), ((j + 1) / n, k / K), ((j + 1) / n, (k + 1) / K), (j / n, (k + 1) / K)])
    return np.array(X), C, UV


# ---------- alas ----------

def posar_ala(X, lado, pose):
    """Dobla la lámina del ala alrededor de la bisagra del hombro, conservando longitudes."""
    ds = (PUNTA_ALA - HOMBRO)
    L = float(np.hypot(*ds))
    ds = ds / L
    hd = np.array([-ds[1], ds[0]])
    q = X[:, :2] - HOMBRO
    s, hh, l = q @ ds, q @ hd, X[:, 2]
    ss = np.linspace(0, 1.4 * L, 400)
    r = np.clip(ss / (0.25 * L), 0, 1)
    th = np.radians(DIEDRO) * r * r * (3 - 2 * r) + np.radians(pose["aleteo"]) * np.clip(ss / L, 0, 1.4) ** 1.2
    px = np.r_[0, np.cumsum(np.cos(th[:-1]) * np.diff(ss))]
    py = np.r_[0, np.cumsum(np.sin(th[:-1]) * np.diff(ss))]
    sp = np.clip(s, 0, None)
    t = np.interp(sp, ss, th)
    s2 = np.where(s > 0, np.interp(sp, ss, px) - l * np.sin(t), s)
    l2 = np.where(s > 0, np.interp(sp, ss, py) + l * np.cos(t), l)
    xy = HOMBRO + s2[:, None] * ds + hh[:, None] * hd
    return np.c_[xy, lado * (l2 + Y0_ALA)]


# ---------- ventosas ----------

def ventosa_base(sm, sn):
    """Medio toro abierto por debajo (va incrustado) con copa central. Radio exterior 1, eje +z."""
    X, C = [], []
    for i in range(sm):
        a = 2 * math.pi * i / sm
        for k in range(sn + 1):
            b = math.pi * k / sn
            r = 0.70 + 0.30 * math.cos(b)
            X.append((r * math.cos(a), r * math.sin(a), 0.34 * math.sin(b)))
    X.append((0, 0, 0.06))
    for i in range(sm):
        i2 = (i + 1) % sm
        for k in range(sn):
            C.append([i * (sn + 1) + k, i2 * (sn + 1) + k, i2 * (sn + 1) + k + 1, i * (sn + 1) + k + 1])
        C.append([i * (sn + 1) + sn, i2 * (sn + 1) + sn, len(X) - 1])
    return np.array(X), C


def anclar_ventosas(D, E):
    """Cada ventosa del isotipo -> (sección, coseno del ángulo en el anillo, radio)."""
    c, u = E["c"], E["u"]
    out = []
    for q, r in D["vent"]:
        nu = np.hypot(*u.T) + 1e-9
        t = np.clip(((q - c) * u).sum(1) / nu ** 2, -1, 1)
        d = np.hypot(*(c + t[:, None] * u - q).T)
        d[:E["j0"] - 2] = 1e9
        j = int(np.argmin(d))
        out.append((j, float(np.clip(t[j], -0.92, 0.92)), max(r, 2.2)))
    return sorted(out)


def matrices_ventosas(E, anclas):
    """Matriz 4x4 (en coordenadas de escena) de cada ventosa, a ambos lados del tentáculo."""
    c, u, lat = E["c"], E["u"], E["lat"]
    out = []
    for j, cf, r in anclas:
        nu = float(np.hypot(*u[j]))
        w = K_LAT * nu
        uh = u[j] / nu
        tg = c[min(j + 1, len(c) - 1)] - c[j - 1]
        tg = tg / np.hypot(*tg)
        sf = math.sqrt(1 - cf * cf)
        for lado in (1, -1):
            p = np.r_[c[j] + cf * u[j], lat[j] + lado * sf * w]
            nr = np.r_[cf / nu * uh, lado * sf / w]
            nr /= np.linalg.norm(nr)
            e1 = np.r_[tg, 0.0]
            e1 = e1 - nr * (e1 @ nr)
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(nr, e1)
            M = np.eye(4)
            M[:3, 0], M[:3, 1], M[:3, 2] = dirv(e1) * r, dirv(e2) * r, dirv(nr) * r
            M[:3, 3] = a3(np.array([p - nr * 0.08 * r]))[0]
            out.append(M)
    return out


# ---------- paso a escena ----------

def a3(X):
    X = np.asarray(X, float)
    return np.c_[(X[:, 0] - CX) * S, X[:, 2] * S, (CY - X[:, 1]) * S]


def dirv(v):
    return np.array([v[0], v[2], -v[1]]) * S


def material(nombre="mat_colibri"):
    m = bpy.data.materials.get(nombre)
    if m is None:
        m = bpy.data.materials.new(nombre)
        m.diffuse_color = (0.55, 0.55, 0.55, 1)
    return m


def objeto(nombre, XYZ, C, col, uv=None, recalc=True, mat=None):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(p) for p in XYZ], [], C)
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    me.shade_smooth()
    if uv is not None:
        capa = me.uv_layers.new(name="UVMap")
        if isinstance(uv, np.ndarray):
            for lp in me.loops:
                capa.data[lp.index].uv = uv[lp.vertex_index]
        else:  # una lista de esquinas por cara, en el orden de C
            orden = {tuple(sorted(c)): i for i, c in enumerate(C)}
            for p in me.polygons:
                i = orden[tuple(sorted(p.vertices))]
                por_v = dict(zip(C[i], uv[i]))
                for li in p.loop_indices:
                    capa.data[li].uv = por_v[me.loops[li].vertex_index]
    me.materials.append(mat or material())
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    return ob


def uv_plano(X):
    return np.c_[(X[:, 0] - 50) / 400, (430 - X[:, 1]) / 400]


def malla_ventosas(nombre, mats, base, col):
    Xb, Cb = base
    X, C = [], []
    for M in mats:
        P = Xb @ M[:3, :3].T + M[:3, 3]
        n0 = np.cross(P[Cb[0][1]] - P[Cb[0][0]], P[Cb[0][2]] - P[Cb[0][0]])
        gira = n0 @ M[:3, 2] < 0
        o = len(X)
        X.extend(P)
        C += [[o + i for i in (reversed(f) if gira else f)] for f in Cb]
    return objeto(nombre, X, C, col, recalc=False)


def construir(D, var, lod, col, pose=POSE0, ventosas="geometria", suf=None):
    """Crea en la colección col los objetos de una variante y un nivel. Devuelve dict nombre->objeto."""
    p = LOD[lod]
    suf = suf or "%s_%s" % (var, lod)
    obs = {}
    E0 = secciones(D, p["n"])
    E = posar_cuerpo(E0, pose)
    if var == "B":
        X, C, UV = cuerpo(E, p["K"])
        obs["cuerpo"] = objeto("colibri_cuerpo_" + suf, a3(X), C, col, uv=UV)
        V, F = hoja(tiras_ala(D), p["ns"], p["m"])
        Xa, Ca = inflar(V, F, altura(V, D["ala"], 7.0, 2.6), 0)
        Vc, Fc = hoja(tiras_cola(D), p["ns"], p["m"])
        Xc, Cc = inflar(Vc, Fc, altura(Vc, D["cola"], 16.0, 8.0), 0)
    else:
        V, F = relleno(D["P2"], p["paso"])
        X, C = inflar(V, F, altura(V, D["P2"], 38.0, 24.0, 1.0), 1.0)
        obs["cuerpo"] = objeto("colibri_cuerpo_" + suf, a3(X), C, col, uv=uv_plano(X))
        V, F = relleno(D["ala"], p["paso"])
        Xa, Ca = inflar(V, F, altura(V, D["ala"], 8.0, 2.5, 0.4), 0.4)
        Vc, Fc = relleno(D["cola"], p["paso"])
        Xc, Cc = inflar(Vc, Fc, altura(Vc, D["cola"], 14.0, 7.0, 0.6), 0.6)
    for lado, nom in ((1, "ala_izq"), (-1, "ala_der")):
        obs[nom] = objeto("colibri_%s_%s" % (nom, suf), a3(posar_ala(Xa, lado, pose)), Ca, col, uv=uv_plano(Xa))
    obs["cola"] = objeto("colibri_cola_" + suf, a3(Xc), Cc, col, uv=uv_plano(Xc))
    if p["vent"] and ventosas in ("geometria", "instancias"):
        base = ventosa_base(*p["vent"])
        if var == "B":
            mats = matrices_ventosas(E, anclar_ventosas(D, E0))
        else:  # sobre las dos caras planas de la pieza extruida
            mats = []
            for q, r in D["vent"]:
                r = max(r, 2.2)
                h = float(altura(np.array([q]), D["P2"], 38.0, 24.0, 1.0)[0])
                for lado in (1, -1):
                    M = np.eye(4)
                    M[:3, 0], M[:3, 1], M[:3, 2] = dirv((1, 0, 0)) * r, dirv((0, lado, 0)) * r, dirv((0, 0, lado)) * r
                    M[:3, 3] = a3(np.array([[q[0], q[1], lado * (h - 0.08 * r)]]))[0]
                    mats.append(M)
        if ventosas == "geometria":
            obs["ventosas"] = malla_ventosas("colibri_ventosas_" + suf, mats, base, col)
        else:
            me = None
            for i, M in enumerate(mats):
                if me is None:
                    ob = objeto("colibri_ventosa_%s_%02d" % (suf, i), base[0], base[1], col, recalc=False)
                    me = ob.data
                else:
                    ob = bpy.data.objects.new("colibri_ventosa_%s_%02d" % (suf, i), me)
                    col.objects.link(ob)
                from mathutils import Matrix
                ob.matrix_world = Matrix(M.tolist())
                obs["ventosa_%02d" % i] = ob
    obs["_E"] = E
    obs["_E0"] = E0
    return obs


def revisar(ob):
    """Conteos y defectos de una malla."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    r = dict(vertices=len(bm.verts), caras=len(bm.faces),
             triangulos=sum(len(f.verts) - 2 for f in bm.faces),
             cuads=sum(len(f.verts) == 4 for f in bm.faces),
             tris=sum(len(f.verts) == 3 for f in bm.faces),
             aristas_no_variedad=sum(not e.is_manifold for e in bm.edges),
             aristas_abiertas=sum(e.is_boundary for e in bm.edges),
             caras_area_cero=sum(f.calc_area() < 1e-12 for f in bm.faces),
             vertices_sueltos=sum(not v.link_edges for v in bm.verts),
             volumen=round(bm.calc_volume(signed=True), 6))
    bm.free()
    return r
