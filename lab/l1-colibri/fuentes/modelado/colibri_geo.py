# Geometría 2D del isotipo (solo lectura del SVG de referencia): trazados -> polilíneas, cadenas y secciones.
# Sin bpy: solo numpy. Unidades: las del viewBox del SVG (x derecha, y abajo).
import re
import numpy as np

_TOK = re.compile(r"[MmLlHhVvCcSsZz]|-?(?:\d+\.\d*|\.\d+|\d+)(?:[eE]-?\d+)?")


def trazados(ruta):
    """Atributos d de cada <path>, en orden de aparición."""
    with open(ruta, encoding="utf-8") as f:
        return re.findall(r'<path d="([^"]+)"', f.read())


def capas(ruta):
    """Grupos <g fill> del SVG, en orden de pintado: lista de (color, [d, ...])."""
    with open(ruta, encoding="utf-8") as f:
        txt = f.read()
    return [(c.lower(), re.findall(r'<path d="([^"]+)"', g))
            for c, g in re.findall(r'<g fill="(#[0-9a-fA-F]+)">(.*?)</g>', txt, re.S)]


def aplanar(d, seg=12):
    """Trazado SVG (M L H V C S Z, absolutos o relativos) -> lista de polilíneas cerradas (N,2)."""
    tok = _TOK.findall(d)
    i, cmd, subs, cur = 0, None, [], None
    p, ini, ctrl = np.zeros(2), np.zeros(2), None

    def par():
        nonlocal i
        v = np.array([float(tok[i]), float(tok[i + 1])])
        i += 2
        return v

    while i < len(tok):
        if tok[i].isalpha():
            cmd = tok[i]
            i += 1
        o = p.copy() if cmd.islower() else np.zeros(2)
        c = cmd.upper()
        if c == "Z":
            p, ctrl = ini.copy(), None
            continue
        if c == "M":
            p = o + par()
            ini, cur, ctrl = p.copy(), [p.copy()], None
            subs.append(cur)
            cmd = "l" if cmd == "m" else "L"
        elif c == "L":
            p, ctrl = o + par(), None
            cur.append(p.copy())
        elif c == "H":
            p, ctrl = np.array([o[0] + float(tok[i]), p[1]]), None
            i += 1
            cur.append(p.copy())
        elif c == "V":
            p, ctrl = np.array([p[0], o[1] + float(tok[i])]), None
            i += 1
            cur.append(p.copy())
        elif c in "CS":
            c1 = o + par() if c == "C" else (2 * p - ctrl if ctrl is not None else p.copy())
            c2 = o + par()
            e = o + par()
            for k in range(1, seg + 1):
                t = k / seg
                cur.append((1 - t) ** 3 * p + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * e)
            p, ctrl = e, c2
    out = []
    for s in subs:
        s = np.array(s)
        s = s[np.r_[True, np.hypot(*np.diff(s, axis=0).T) > 1e-9]]
        if len(s) > 1 and np.hypot(*(s[0] - s[-1])) < 1e-9:
            s = s[:-1]
        out.append(s)
    return out


def cerca(P, q):
    return int(np.argmin(((P - np.asarray(q, float)) ** 2).sum(1)))


def cadena(P, i0, i1, s=1):
    """Puntos de la polilínea cerrada P de i0 a i1 caminando en sentido s (+1 o -1)."""
    idx, i = [i0], i0
    while i != i1:
        i = (i + s) % len(P)
        idx.append(i)
    return P[idx]


def _acum(ch):
    return np.r_[0.0, np.cumsum(np.hypot(*np.diff(ch, axis=0).T))]


def largo(ch):
    return float(_acum(np.asarray(ch))[-1])


def remuestrear(ch, n):
    """n+1 puntos equidistantes en longitud de arco, extremos incluidos."""
    ch = np.asarray(ch, float)
    d = _acum(ch)
    t = np.linspace(0, d[-1], n + 1)
    return np.c_[np.interp(t, d, ch[:, 0]), np.interp(t, d, ch[:, 1])]


def partir(ch, L):
    """Divide la cadena a la longitud de arco L: (raíz, resto), compartiendo el punto de corte."""
    d = _acum(ch)
    k = int(np.searchsorted(d, L))
    pt = np.array([np.interp(L, d, ch[:, 0]), np.interp(L, d, ch[:, 1])])
    return np.vstack([ch[:k], pt]), np.vstack([pt, ch[k:]])


def dist_poligono(Q, poly):
    """Distancia de cada punto de Q (N,2) al contorno cerrado poly (M,2)."""
    a, b = poly, np.roll(poly, -1, 0)
    ab = b - a
    l2 = (ab ** 2).sum(1) + 1e-12
    out = np.empty(len(Q))
    for k in range(0, len(Q), 1500):
        q = Q[k:k + 1500, None, :]
        t = np.clip(((q - a) * ab).sum(2) / l2, 0, 1)
        out[k:k + 1500] = np.sqrt((((a + t[..., None] * ab) - q) ** 2).sum(2).min(1))
    return out


def dentro(Q, poly):
    """Par-impar: qué puntos de Q están dentro del contorno cerrado poly."""
    a, b = poly, np.roll(poly, -1, 0)
    out = np.empty(len(Q), bool)
    for k in range(0, len(Q), 4000):
        x, y = Q[k:k + 4000, 0, None], Q[k:k + 4000, 1, None]
        dy = b[:, 1] - a[:, 1]
        dy = np.where(np.abs(dy) < 1e-30, 1e-30, dy)
        c = ((a[:, 1] > y) != (b[:, 1] > y)) & (x < (b[:, 0] - a[:, 0]) * (y - a[:, 1]) / dy + a[:, 0])
        out[k:k + 4000] = c.sum(1) % 2 == 1
    return out


def suavizar(M, v=1):
    M = np.array(M, float)
    for _ in range(v):
        M[1:-1] = (M[:-2] + 2 * M[1:-1] + M[2:]) / 4
    return M


def espina(A, B, n, fino=360):
    """Secciones de un miembro entre dos cadenas A y B que comparten extremos.

    Empareja las dos cadenas de forma monótona minimizando la suma de cuerdas al cuadrado
    (alineamiento dinámico): las secciones nunca se cruzan y en los codos se abren en abanico.
    Devuelve (a, b, oblicuidad): n+1 parejas equidistantes sobre la línea media y el mayor
    desvío, en grados, entre una cuerda y la perpendicular a la línea media.
    (Un primer intento lanzando la normal desde la línea media falló en el codo cabeza-pecho.)
    """
    a, b = remuestrear(A, fino), remuestrear(B, fino)
    d = ((a[:, None] - b[None]) ** 2).sum(2)
    N = fino + 1
    acc = np.full((N + 1, N + 1), np.inf)
    acc[0, 0] = 0.0
    for i in range(1, N + 1):
        fila, ant, di = acc[i], acc[i - 1], d[i - 1]
        for j in range(1, N + 1):
            fila[j] = di[j - 1] + min(ant[j], fila[j - 1], ant[j - 1])
    i, j, cam = N, N, []
    while i > 1 or j > 1:
        cam.append((i - 1, j - 1))
        k = int(np.argmin((acc[i - 1, j - 1], acc[i - 1, j], acc[i, j - 1])))
        i, j = (i - 1, j - 1) if k == 0 else ((i - 1, j) if k == 1 else (i, j - 1))
    cam.append((0, 0))
    cam = np.array(cam[::-1])
    pa, pb = a[cam[:, 0]], b[cam[:, 1]]
    s = _acum((pa + pb) / 2) + np.arange(len(cam)) * 1e-9
    t = np.linspace(0, s[-1], n + 1)
    ea = np.c_[np.interp(t, s, pa[:, 0]), np.interp(t, s, pa[:, 1])]
    eb = np.c_[np.interp(t, s, pb[:, 0]), np.interp(t, s, pb[:, 1])]
    T = np.gradient((ea + eb) / 2, axis=0)
    T /= np.hypot(*T.T)[:, None] + 1e-12
    c = ea - eb
    lc = np.hypot(*c.T)
    ok = lc > 2.0
    obl = np.degrees(np.arcsin(np.clip(np.abs((T[ok] * c[ok]).sum(1)) / lc[ok], 0, 1)))
    return ea, eb, float(obl.max()) if ok.any() else 0.0
