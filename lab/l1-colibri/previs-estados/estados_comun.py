"""ES-0022 · Fuente única de tiempos, poses y cámaras de los tres estados del colibrí.

Python puro (sin bpy): lo usan e1_construir.py, e2_animatica.py, e3_lamina.py y e4_verificar.py.
Unidades: la malla V1 mide ~0,9 de pico a punta de ala; aquí 1 unidad = 1 m nominal (no es
escala biológica). Ejes de autoría: +X hacia el pico, +Z arriba, diestro.
"""
import math

FPS = 24
F_FIN = 384                      # 16 s
ESTADOS = [
    dict(id="E1", nombre="reposo escultórico", inicio=0, decisivo=84, fin=120),
    dict(id="E2", nombre="inicio del vuelo", inicio=120, decisivo=157, fin=204),
    dict(id="E3", nombre="desplazamiento hacia otro mundo", inicio=204, decisivo=276, fin=384),
]
# Fotogramas clave: (estado, momento, fotograma). El final de E1/E2 es el último fotograma propio.
CLAVES = [("E1", "inicio", 0), ("E1", "decisivo", 84), ("E1", "final", 119),
          ("E2", "inicio", 120), ("E2", "decisivo", 157), ("E2", "final", 203),
          ("E3", "inicio", 204), ("E3", "decisivo", 276), ("E3", "final", 384)]
FORMATOS = {"16x9": dict(sufijo="H", video=(640, 360), aspecto=16 / 9),
            "9x16": dict(sufijo="V", video=(360, 640), aspecto=9 / 16)}
SENSOR = 36.0                    # mm en el lado largo del encuadre

# ---------- interpolación ----------


def suave(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def pista(claves, f):
    """Cúbica monótona (Fritsch-Carlson) por claves (fotograma, valor): sin rebotes."""
    n = len(claves)
    if f <= claves[0][0]:
        return float(claves[0][1])
    if f >= claves[-1][0]:
        return float(claves[-1][1])
    xs = [c[0] for c in claves]
    ys = [float(c[1]) for c in claves]
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    m[0] = m[-1] = 0.0           # reposa en los extremos
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            s = a * a + b * b
            if s > 9:
                k = 3 / math.sqrt(s)
                m[i], m[i + 1] = k * a * d[i], k * b * d[i]
    i = max(j for j in range(n - 1) if xs[j] <= f)
    h = xs[i + 1] - xs[i]
    t = (f - xs[i]) / h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i]
            + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])


# ---------- álgebra mínima ----------

def v_suma(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_resta(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_esc(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def v_punto(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_cruz(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def v_norma(a):
    return math.sqrt(v_punto(a, a))


def v_unit(a):
    n = v_norma(a)
    return (a[0] / n, a[1] / n, a[2] / n)


# ---------- recorrido del colibrí ----------

ORIGEN = (0.0, 0.0, 1.6)         # reposo: suspendido sobre el pedestal del mundo 1
S_CLAVES = [(150, 0.0), (204, 0.45), (252, 2.1), (336, 8.4), (384, 10.4)]   # distancia recorrida
S_RECTA, S_TOTAL, GIRO_TOTAL = 0.8, 10.4, math.radians(30.0)               # gira a su izquierda, hacia el mundo 2
Z_CLAVES = [(0, 1.6), (120, 1.6), (150, 1.53), (156, 1.55), (170, 1.80), (204, 2.05), (276, 2.25), (384, 2.1)]
CABECEO = [(0, 0), (120, 0), (150, -7), (160, 12), (204, 6), (260, -6), (384, -3)]       # grados, + pico arriba
ALABEO = [(0, 0), (204, 0), (252, -8), (330, -7), (384, -2)]                         # grados, + inclina a su derecha
RESPIRA_T = 72                   # fotogramas por respiración (3 s)
RESPIRA_Z, RESPIRA_CABECEO, RESPIRA_ALA = 0.010, 0.8, 1.5     # vaivén (m), cabeceo y alas (grados) de la respiración


def _rumbo_en(s):
    return GIRO_TOTAL * suave((s - S_RECTA) / (S_TOTAL - S_RECTA))


def _tabla():
    pts, x, y, ds = [(0.0, 0.0)], 0.0, 0.0, 0.005
    n = int(round(S_TOTAL / ds))
    for i in range(n):
        th = _rumbo_en((i + 0.5) * ds)
        x += math.cos(th) * ds
        y += math.sin(th) * ds
        pts.append((x, y))
    return pts, ds


_TABLA, _DS = _tabla()


def planta(s):
    s = min(S_TOTAL, max(0.0, s))
    t = s / _DS
    i = min(len(_TABLA) - 2, int(t))
    a, b, k = _TABLA[i], _TABLA[i + 1], t - i
    return (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)


def peso_reposo(f):
    """1 en el reposo; se apaga al empezar la anticipación."""
    return 1.0 - suave((f - 120) / 14.0)


def colibri(f):
    """Pose de la raíz en el fotograma f: posición, rumbo/cabeceo/alabeo en radianes, rumbo del recorrido."""
    s = pista(S_CLAVES, f)
    x, y = planta(s)
    z = pista(Z_CLAVES, f) + RESPIRA_Z * math.sin(2 * math.pi * f / RESPIRA_T) * peso_reposo(f)
    rumbo = _rumbo_en(s)
    cab = pista(CABECEO, f) + RESPIRA_CABECEO * math.sin(2 * math.pi * f / RESPIRA_T + 0.6) * peso_reposo(f)
    return dict(pos=(x, y, z), rumbo=rumbo, cabeceo=math.radians(cab), alabeo=math.radians(pista(ALABEO, f)), s=s)


# ---------- alas (rotación rígida en el hombro) ----------

HOMBRO = (0.0725, 0.00875, -0.0175)           # de colibri_malla.HOMBRO e Y0_ALA; el derecho, y negativa
FASE = [(150, 0.0), (174, 2.0), (204, 5.75), (384, 36.0), (420, 42.0)]    # ciclos acumulados: 12 -> 6 fotogramas por aleteo
# El batido es el propio despliegue: arriba el ala vuelve casi a la pose del isotipo, abajo queda tendida.
ALA_CENTRO = [(0, 0), (120, 0), (150, -5), (162, 46), (384, 48)]     # grados de despliegue medio (0 = pose del isotipo)
ALA_AMPL = [(150, 0), (158, 26), (172, 40), (384, 40)]               # amplitud: de 8 (arriba) a 88 (ala tendida), nunca cuelga
ALA_BARRE = [(150, 0), (170, 48), (384, 48)]                        # barrido hacia delante en la bajada
ALA_RECOGE = [(0, 0), (120, 0), (150, -6), (162, 0), (384, 0)]       # en la anticipación se recogen hacia atrás


def alas(f):
    """Ángulos en radianes: abre (alfa), barre (sigma), bate (psi, sin uso: 0)."""
    fase = pista(FASE, f)
    c = math.cos(2 * math.pi * fase)
    abre = pista(ALA_CENTRO, f) - pista(ALA_AMPL, f) * c
    abre += RESPIRA_ALA * math.sin(2 * math.pi * f / RESPIRA_T) * peso_reposo(f)
    barre = pista(ALA_RECOGE, f) + pista(ALA_BARRE, f) * (1 - c) / 2
    return dict(abre=math.radians(abre), barre=math.radians(barre), bate=0.0, fase=fase)


# ---------- cola (rígida) ----------

RAIZ_COLA = (-0.03, 0.0, -0.06)
COLA_SUBE = [(0, 0), (120, 0), (150, -4), (170, 14), (204, 18), (384, 18)]


def cola(f):
    return math.radians(pista(COLA_SUBE, f) + 1.0 * math.sin(2 * math.pi * f / RESPIRA_T + 1.2) * peso_reposo(f))


# ---------- cabeza (hueso) ----------

CABEZA_GIRA = [(0, 3), (56, 3), (96, -7), (124, -4), (150, 0), (204, 0), (250, 6), (330, 5), (384, 2)]  # + a su izquierda
CABEZA_BAJA = [(0, 0), (120, 0), (150, 6), (162, -5), (204, 0), (384, 0)]


def cabeza(f):
    return dict(gira=math.radians(pista(CABEZA_GIRA, f)), baja=math.radians(pista(CABEZA_BAJA, f)))


# ---------- tentáculo (cadena de huesos) ----------

N_TENT = 8
# Enrosque total en grados (+ aprieta la espiral, - la abre), repartido hacia la punta.
ENROSQUE = [(0, 0), (120, 0), (150, 70), (158, 40), (172, -58), (204, -30), (384, -30)]
RETARDO = 6.0                    # fotogramas de retraso de la punta respecto de la base (arrastre)
ONDA_AMPL = [(0, 2.5), (120, 2.5), (150, 1.0), (204, 5.0), (384, 5.0)]       # grados por hueso, en el plano
ONDA_T = [(0, 60), (120, 60), (204, 20), (384, 20)]
LADO_AMPL = [(0, 2.0), (120, 2.0), (204, 4.0), (384, 4.0)]                   # grados por hueso, lateral
LADO_T = 90


def _fase_onda(f):
    # integra 1/T para que el cambio de periodo no dé saltos
    acc, paso, x = 0.0, 1.0, 0.0
    while x < f:
        h = min(paso, f - x)
        acc += h / pista(ONDA_T, x + h / 2)
        x += h
    return acc


_FASE_ONDA = [_fase_onda(f) for f in range(F_FIN + 1)]


def tentaculo(f):
    """Lista de (enrosque, lateral) en radianes por hueso, de la base a la punta."""
    pesos = [((k + 1) / N_TENT) ** 1.6 for k in range(N_TENT)]
    total = sum(pesos)
    fo = _FASE_ONDA[int(min(F_FIN, max(0, round(f))))]
    out = []
    for k in range(N_TENT):
        u = (k + 1) / N_TENT
        c = pista(ENROSQUE, f - RETARDO * u) * pesos[k] / total
        c += pista(ONDA_AMPL, f) * (0.3 + 0.7 * u) * math.sin(2 * math.pi * (fo - 0.9 * u))
        lat = pista(LADO_AMPL, f) * u * math.sin(2 * math.pi * (f / LADO_T - 0.6 * u))
        lat += -0.25 * pista(ALABEO, f) * u       # en el viraje la punta se abre hacia fuera
        out.append((math.radians(c), math.radians(lat)))
    return out


# ---------- escenario neutro ----------

MUNDO2_DESVIO, MUNDO2_DISTANCIA = math.radians(44.0), 15.0   # desde el final del recorrido: a la izquierda del rumbo
UMBRALES_S = (1.6, 3.6, 5.6, 7.6, 9.6, 11.6, 13.6)           # franjas en el suelo que cruzan el recorrido y su prolongación
# Hitos bajos y cercanos al recorrido (en pantalla quedan por debajo del colibrí): s, a la izquierda, lado, alto
HITOS = ((2.6, 3.2, 0.7, 0.20), (4.6, 3.2, 0.8, 0.25), (6.6, 3.2, 0.9, 0.30), (8.6, 3.2, 1.0, 0.35),
         (10.6, 3.2, 1.0, 0.40))


def _a_la_izquierda(s, lat, z):
    """Punto a `lat` metros a la izquierda del recorrido en s; más allá del final, sigue recto."""
    x, y = planta(s)
    th = _rumbo_en(s)
    mas = max(0.0, s - S_TOTAL)
    x, y = x + math.cos(th) * mas, y + math.sin(th) * mas
    return (x - math.sin(th) * lat, y + math.cos(th) * lat, z), th


def mundos():
    """Volúmenes neutros: (nombre, centro, medidas, giro en Z en radianes, forma).

    MUNDO1: de donde sale. TRAMO: referencias del trayecto, al lado izquierdo (el que ve la cámara detrás del
    colibrí): umbrales en el suelo e hitos que crecen hacia el destino. MUNDO2: conjunto compacto al que vira.
    """
    out = [
        ("MUNDO1_pedestal", (0, 0, 0.5), (0.30, 0.30, 1.0), 0.0, "cilindro"),
        ("MUNDO1_peana", (0, 0, 0.06), (1.5, 1.5, 0.12), 0.0, "cilindro"),
    ]
    for i, s in enumerate(UMBRALES_S):
        c, th = _a_la_izquierda(s, 4.0, 0.03)
        out.append(("TRAMO_umbral_%d" % i, c, (0.5, 9.0, 0.06), th, "caja"))
    for i, (s, lat, lado, alto) in enumerate(HITOS):
        c, th = _a_la_izquierda(s, lat, alto / 2)
        out.append(("TRAMO_hito_%d" % i, c, (lado, lado, alto), th, "caja"))
    fin = colibri(F_FIN)
    g = fin["rumbo"] + MUNDO2_DESVIO
    u, v = (math.cos(g), math.sin(g)), (-math.sin(g), math.cos(g))

    def en2(av, lat, z):
        d = MUNDO2_DISTANCIA + av
        return (fin["pos"][0] + u[0] * d + v[0] * lat, fin["pos"][1] + u[1] * d + v[1] * lat, z)

    out += [
        ("MUNDO2_base", en2(0.0, 0.0, 0.15), (3.0, 3.0, 0.3), g, "caja"),
        ("MUNDO2_torre", en2(0.4, -0.5, 1.8), (1.0, 1.3, 3.6), g, "caja"),
        ("MUNDO2_cuerpo", en2(-0.4, 0.7, 1.2), (0.9, 1.2, 2.4), g, "caja"),
    ]
    return out


def esquinas(vol):
    """Las ocho esquinas de un volumen de mundos()."""
    _, c, m, g, _ = vol
    co, si = math.cos(g), math.sin(g)
    pts = []
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5):
            for sz in (-0.5, 0.5):
                lx, ly = sx * m[0], sy * m[1]
                pts.append((c[0] + co * lx - si * ly, c[1] + si * lx + co * ly, c[2] + sz * m[2]))
    return pts


def mundo2_en_cuadro(formato, f):
    """Caja en pantalla del mundo 2 y su estado: asoma (alguna esquina dentro), entero (todas dentro) o
    fuera (la caja no toca el encuadre). Ni entero ni fuera = cortado por un borde."""
    cam = camara(formato, f)
    ps = [proyectar(cam, p) for v in mundos() if v[0].startswith("MUNDO2") for p in esquinas(v)]
    if all(p is None for p in ps):
        return dict(asoma=False, entero=False, fuera=True, caja=None)
    if any(p is None for p in ps):
        return dict(asoma=False, entero=False, fuera=False, caja=None)
    dentro = [abs(x) <= 1 and abs(y) <= 1 for x, y in ps]
    xs, ys = [p[0] for p in ps], [p[1] for p in ps]
    caja = (min(xs), max(xs), min(ys), max(ys))
    fuera = caja[0] > 1 or caja[1] < -1 or caja[2] > 1 or caja[3] < -1
    return dict(asoma=any(dentro), entero=all(dentro), fuera=fuera, caja=caja)


def mundo2_cortado(formato):
    """Fotogramas en que el mundo 2 está cortado por un borde del encuadre (ni fuera ni entero)."""
    out = []
    for f in range(F_FIN + 1):
        m = mundo2_en_cuadro(formato, f)
        if not (m["fuera"] or m["entero"]):
            out.append(f)
    return out


# ---------- cámaras ----------
# Claves por formato: fotograma -> beta (acimut respecto del perfil derecho, + hacia el frente), eps (elevación),
# d (distancia), mm (focal equivalente sobre 36 mm en el lado largo), sx, sy (posición prevista del colibrí en
# pantalla, -1..1). La cámara va montada sobre el rumbo del recorrido: no hay cortes ni cambia de lado.
CAM = {
    "16x9": [
        dict(f=0, beta=30, eps=4, d=5.2, mm=50, sx=-0.30, sy=-0.04),
        dict(f=84, beta=0, eps=2, d=4.3, mm=50, sx=-0.33, sy=0.0),
        dict(f=120, beta=-2, eps=3, d=4.2, mm=50, sx=-0.33, sy=0.0),
        dict(f=157, beta=-18, eps=7, d=4.2, mm=50, sx=-0.28, sy=-0.10),
        dict(f=204, beta=-28, eps=8, d=4.3, mm=45, sx=-0.22, sy=-0.14),
        dict(f=276, beta=-24, eps=9, d=4.0, mm=40, sx=-0.25, sy=-0.02),
        dict(f=336, beta=-26, eps=8, d=4.0, mm=40, sx=-0.32, sy=-0.06),
        dict(f=384, beta=-28, eps=7, d=4.2, mm=40, sx=-0.38, sy=-0.12),
    ],
    "9x16": [
        dict(f=0, beta=30, eps=4, d=4.2, mm=50, sx=0.0, sy=-0.12),
        dict(f=84, beta=0, eps=2, d=3.4, mm=50, sx=-0.04, sy=-0.15),
        dict(f=120, beta=-4, eps=3, d=3.4, mm=50, sx=-0.04, sy=-0.15),
        dict(f=157, beta=-8, eps=12, d=3.9, mm=45, sx=-0.04, sy=-0.20),
        dict(f=204, beta=-24, eps=16, d=4.0, mm=35, sx=-0.16, sy=-0.24),
        dict(f=276, beta=-27, eps=13, d=3.6, mm=35, sx=-0.16, sy=-0.26),
        dict(f=336, beta=-31, eps=12, d=3.6, mm=35, sx=-0.22, sy=-0.30),
        dict(f=384, beta=-33, eps=11, d=3.8, mm=35, sx=-0.28, sy=-0.36),
    ],
}
# Alto previsto del colibrí (fracción del alto del encuadre) por estado y formato: objetivo de diseño.
ALTO_PREVISTO = {
    "16x9": {"E1": (0.35, 0.62), "E2": (0.22, 0.62), "E3": (0.22, 0.60)},
    "9x16": {"E1": (0.22, 0.45), "E2": (0.12, 0.45), "E3": (0.12, 0.40)},
}
AREA_MIN_E3 = 0.06               # la caja del colibrí ocupa al menos el 6 % del encuadre en los fotogramas clave de E3
BETA_MAX_ATRAS = 35.0            # la cámara no pasa de 35° por detrás del perfil: nunca la espalda
MUNDO2_ASOMA_ANTES_DE = 300      # el mundo 2 ya debe verse en este fotograma
MARGEN = 0.96                    # la caja del colibrí debe caber en el 96 % central en todo fotograma
TOL_CENTRO = 0.03                # desvío admitido del punto de referencia respecto de (sx, sy)


def campos(formato, mm):
    """(campo horizontal, campo vertical) en radianes para una focal equivalente."""
    largo = 2 * math.atan(SENSOR / (2 * mm))
    corto = 2 * math.atan(SENSOR * 9 / 16 / (2 * mm))
    return (largo, corto) if formato == "16x9" else (corto, largo)


def camara(formato, f):
    """Cámara del fotograma f: pos, base (der, arr, frente), objetivo, focal y campos."""
    cl = CAM[formato]
    v = {k: pista([(c["f"], c[k]) for c in cl], f) for k in ("beta", "eps", "d", "mm", "sx", "sy")}
    col = colibri(f)
    b, e = math.radians(v["beta"]), math.radians(v["eps"])
    lx, ly, lz = math.sin(b) * math.cos(e), -math.cos(b) * math.cos(e), math.sin(e)
    c, s = math.cos(col["rumbo"]), math.sin(col["rumbo"])
    pos = v_suma(col["pos"], v_esc((c * lx - s * ly, s * lx + c * ly, lz), v["d"]))
    ch, cv = campos(formato, v["mm"])
    tx, ty = math.tan(ch / 2), math.tan(cv / 2)
    d0 = v_unit(v_resta(col["pos"], pos))
    frente = d0
    for _ in range(4):           # punto fijo: que el colibrí caiga en (sx, sy) sin alabeo de cámara
        der = v_unit(v_cruz(frente, (0, 0, 1)))
        arr = v_cruz(der, frente)
        frente = v_unit(v_resta(v_resta(d0, v_esc(der, v["sx"] * tx * v_punto(d0, frente))),
                                v_esc(arr, v["sy"] * ty * v_punto(d0, frente))))
    der = v_unit(v_cruz(frente, (0, 0, 1)))
    arr = v_cruz(der, frente)
    objetivo = v_suma(pos, v_esc(frente, v_punto(v_resta(col["pos"], pos), frente)))
    return dict(pos=pos, der=der, arr=arr, frente=frente, objetivo=objetivo, mm=v["mm"],
                campo_h=ch, campo_v=cv, sx=v["sx"], sy=v["sy"], d=v["d"], beta=v["beta"], eps=v["eps"])


def proyectar(cam, p):
    """Punto de mundo -> (x, y) en -1..1, o None si queda detrás de la cámara."""
    q = v_resta(p, cam["pos"])
    z = v_punto(q, cam["frente"])
    if z <= 0.05:
        return None
    return (v_punto(q, cam["der"]) / (z * math.tan(cam["campo_h"] / 2)),
            v_punto(q, cam["arr"]) / (z * math.tan(cam["campo_v"] / 2)))


def estado_de(f):
    for e in ESTADOS:
        if f < e["fin"] or e is ESTADOS[-1]:
            return e["id"]


def parametros():
    """Valores de diseño y cifras derivadas de ellos (no son mediciones sobre la malla).

    e1_construir.py los vuelca a parametros-estados.json; estados.md cita estas claves.
    """
    fs = list(range(F_FIN + 1))
    r = lambda v, n=3: round(float(v), n)
    z = [pista(Z_CLAVES, f) for f in fs]
    enr = [pista(ENROSQUE, f) for f in fs]
    gira = [pista(CABEZA_GIRA, f) for f in fs]
    baja = [pista(CABEZA_BAJA, f) for f in fs]
    cab = [pista(CABECEO, f) for f in fs]
    ala = [pista(ALABEO, f) for f in fs]
    sube = [pista(COLA_SUBE, f) for f in fs]
    fase = [pista(FASE, f) for f in fs]
    abre = [math.degrees(alas(f)["abre"]) for f in fs]
    barre = [math.degrees(alas(f)["barre"]) for f in fs]
    f_hunde = min(range(120, 205), key=lambda f: z[f])
    f_enr, f_abre = max(fs, key=lambda f: enr[f]), min(fs, key=lambda f: enr[f])
    cams = {}
    for fm, claves in CAM.items():
        eps = [pista([(c["f"], c["eps"]) for c in claves], f) for f in fs]
        cams[fm] = dict(
            claves=claves,
            acimut_inicio_grados=claves[0]["beta"], acimut_final_grados=claves[-1]["beta"],
            distancia_E1_m=[claves[0]["d"], claves[1]["d"]],
            elevacion_E2_grados=[r(min(eps[120:205]), 1), r(max(eps[120:205]), 1)],
            focal_E3_mm=[r(pista([(c["f"], c["mm"]) for c in claves], 204), 1), claves[-1]["mm"]])
    return dict(
        id="ES-0022", naturaleza="valores de diseño de estados_comun.py y cifras derivadas; no son mediciones",
        tiempos=dict(fps=FPS, fotograma_final=F_FIN, fotogramas=F_FIN + 1, duracion_s=F_FIN / FPS,
                     estados=[dict(e, duracion_s=(e["fin"] - e["inicio"]) / FPS) for e in ESTADOS]),
        respiracion=dict(periodo_s=RESPIRA_T / FPS, vaiven_m=RESPIRA_Z, cabeceo_grados=RESPIRA_CABECEO,
                         alas_grados=RESPIRA_ALA),
        cabeza=dict(giro_E1_grados=[r(min(gira[:121]), 1), r(max(gira[:121]), 1)],
                    recorrido_del_giro_E1_grados=r(max(gira[:121]) - min(gira[:121]), 1),
                    giro_E3_min_grados=r(min(gira[204:]), 1),
                    baja_grados=[r(min(baja), 1), r(max(baja), 1)],
                    fotograma_baja_min=min(fs, key=lambda f: baja[f]),
                    fotograma_baja_max=max(fs, key=lambda f: baja[f])),
        anticipacion=dict(fotogramas=[120, 150], duracion_s=(150 - 120) / FPS,
                          hundimiento_m=r(z[0] - z[f_hunde]), fotograma_mas_bajo=f_hunde,
                          cabeceo_min_grados=r(min(cab), 1)),
        despegue=dict(subida_al_final_de_E2_m=r(z[204] - z[0]), cabeceo_max_grados=r(max(cab), 1),
                      fotograma_cabeceo_max=max(fs, key=lambda f: cab[f])),
        tentaculo=dict(huesos=N_TENT, enrosque_max_grados=r(enr[f_enr], 1), fotograma_enrosque_max=f_enr,
                       apertura_max_grados=r(-enr[f_abre], 1), fotograma_apertura_max=f_abre,
                       apertura_en_viaje_grados=r(-enr[-1], 1), retardo_de_la_punta_fotogramas=RETARDO,
                       onda_reposo_grados_por_hueso=ONDA_AMPL[0][1], onda_vuelo_grados_por_hueso=ONDA_AMPL[-1][1],
                       lateral_reposo_grados_por_hueso=LADO_AMPL[0][1], lateral_vuelo_grados_por_hueso=LADO_AMPL[-1][1]),
        aleteo=dict(fotograma_inicio=150,
                    batidos_por_s_despegue=r((fase[174] - fase[150]) / ((174 - 150) / FPS), 2),
                    batidos_por_s_vuelo=r((fase[384] - fase[204]) / ((384 - 204) / FPS), 2),
                    fotogramas_por_batido_vuelo=r((384 - 204) / (fase[384] - fase[204]), 2),
                    despliegue_en_vuelo_grados=[r(min(abre[204:]), 1), r(max(abre[204:]), 1)],
                    despliegue_en_reposo_max_grados=r(max(abs(a) for a in abre[:121]), 2),
                    barrido_max_grados=r(max(barre), 1)),
        cola=dict(sube_max_grados=r(max(sube), 1)),
        recorrido=dict(longitud_m=S_TOTAL, giro_a_su_izquierda_grados=r(math.degrees(GIRO_TOTAL), 1),
                       alabeo_max_grados=r(max(abs(a) for a in ala), 1), altura_reposo_m=z[0],
                       altura_max_m=r(max(z)), altura_final_m=r(z[-1])),
        escenario=dict(mundo2_desvio_del_rumbo_final_grados=r(math.degrees(MUNDO2_DESVIO), 1),
                       mundo2_distancia_al_final_m=MUNDO2_DISTANCIA, umbrales=len(UMBRALES_S), hitos=len(HITOS),
                       alto_de_los_hitos_m=[h[3] for h in HITOS],
                       volumenes=[dict(nombre=v[0], centro=[r(c) for c in v[1]], medidas=list(v[2]),
                                       giro_grados=r(math.degrees(v[3]), 1), forma=v[4]) for v in mundos()]),
        camaras=cams, alto_previsto=ALTO_PREVISTO, area_min_E3=AREA_MIN_E3, beta_max_atras_grados=BETA_MAX_ATRAS,
        mundo2_asoma_antes_de_fotograma=MUNDO2_ASOMA_ANTES_DE, margen=MARGEN, tolerancia_centro=TOL_CENTRO)
