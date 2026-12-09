"""Trayectoria de cámara del Laboratorio 0: fuente única de la fórmula.

Python puro, sin dependencias. Lo importan blockout.py (dentro de Blender)
y verificar.py (fuera). La descripción en prosa está en
06-trayectorias-de-camara.md; si difieren, manda este archivo y se corrige
el documento.

Convenciones: metros; ejes de Blender (Z arriba, diestro); ángulos en grados
salvo que el nombre diga otra cosa; cuaterniones (w, x, y, z).
Todo es provisional: tema sintético y geometría de cajas grises.
"""

import math
import random

FPS = 24
FOTOGRAMA_FINAL = 576  # 24 s nominales

# Espiral cónica, lineal en u.
AZIMUT_INICIAL = -30.0
GIRO_TOTAL = 300.0
RADIO_INICIAL, RADIO_FINAL = 18.0, 7.0
ALTURA_INICIAL, ALTURA_FINAL = 4.2, 1.4

LADO_LARGO_MM = 36.0  # sensor equivalente en el lado largo del encuadre

FORMATOS = {"16x9": (16, 9), "9x16": (9, 16)}
SUFIJO = {"16x9": "H", "9x16": "V"}
RESOLUCION = {"16x9": (480, 270), "9x16": (270, 480)}

PLANO_CERCANO = 0.1  # metros; también es el recorte cercano de las cámaras
DESPEJE_MINIMO = 1.5  # metros entre la cámara y cualquier volumen, siempre

# Escena fija.
NUCLEO = (0.0, 0.0, 1.0)
NUCLEO_RADIO, NUCLEO_MEDIO_ALTO = 0.4, 0.5
RADIO_MUNDOS = 6.0
AZIMUT_MUNDOS = {"A": 60.0, "B": 135.0, "C": 250.0}
ANCHO_MUNDO, ALTO_MUNDO, FONDO_MUNDO = 2.4, 1.6, 1.2
# El Mundo C es un pórtico (ronda 3). Tres diferencias con A y B:
# - delgado (0,5 m de fondo), para que se lea el hueco y no un bloque;
# - girado: su cara mira al azimut 186, hacia donde está la cámara cuando
#   llegan las piezas (fotograma 461), en lugar de mirar al centro (70);
# - más cerca del centro (4,2 m) y 5 grados antes: a 6 m ninguna orientación
#   deja DESPEJE_MINIMO con la cámara, que al final pasa a 7 m del eje.
RADIO_PROPIO = {"A": RADIO_MUNDOS, "B": RADIO_MUNDOS, "C": 4.2}
FONDO_PROPIO = {"A": FONDO_MUNDO, "B": FONDO_MUNDO, "C": 0.5}
GIRO_PROPIO = {"A": 0.0, "B": 0.0, "C": 116.0}  # cara a azimut + 180 + giro
HUECO_C = 0.64 * ANCHO_MUNDO  # ancho libre entre pilares
ALTO_HUECO_C = 0.75 * ALTO_MUNDO  # alto libre bajo el dintel

# Piezas de cada mundo: de dispersas a asentadas en fila a su pie.
SEMILLA_PIEZAS = 11
PIEZAS_POR_MUNDO = 12
LADO_PIEZA = 0.25
DISPERSION = (1.8, 3.8)  # metros al centro de su mundo, al azar
ASIENTO = {"A": (72, 216), "B": (216, 360), "C": (360, 504)}  # tramo en fotogramas

# Anclas: (plano, fotograma).
ANCLAS = [
    ("L0-P01", 0),
    ("L0-P02", 144),
    ("L0-P03", 288),
    ("L0-P04", 432),
    ("L0-P05", 576),
]

# Apoyos del plano 4 en vertical: salida de B y llegada a C.
APOYOS = {
    "16x9": [],
    "9x16": [("L0-P04a", 380), ("L0-P04c", 461)],
}

# Punto de mira: claves (fotograma, punto). Entre claves, mezcla suave.
MIRA = {
    "16x9": [
        (0, (0.0, 0.0, 3.6)),
        (144, (2.16, 6.59, 0.8)),
        (288, (-5.24, 4.01, 0.8)),
        (432, (0.0, 0.0, 0.4)),
        (576, (0.0, 0.0, 1.0)),
    ],
    "9x16": [
        (0, (0.0, 0.0, 3.6)),
        (144, (3.0, 5.2, 1.6)),
        (288, (-4.24, 4.24, 1.4)),
        (380, (-1.51, 2.52, 1.41)),
        (432, (0.0, 0.0, 1.1)),
        (461, (-1.15, -3.16, 1.2)),
        (576, (0.0, 0.0, 1.3)),
    ],
}

# Lente: claves (fotograma, focal equivalente en mm sobre 36 mm de lado largo).
FOCAL = {
    "16x9": [(0, 24.0), (144, 35.0), (288, 40.0), (432, 24.0), (576, 70.0)],
    "9x16": [
        (0, 24.0),
        (144, 35.0),
        (288, 35.0),
        (380, 24.0),
        (432, 24.0),
        (461, 24.0),
        (576, 70.0),
    ],
}

# Relevo de piezas (plano 4): de B al núcleo y del núcleo a C, por el suelo.
RELEVO_PIEZAS = 5
RELEVO_INICIO, RELEVO_FIN = 360, 504
RELEVO_SEPARACION = 0.175  # en fracción del recorrido B -> núcleo -> C
RELEVO_RITMO = 7.4  # avance del recorrido por unidad de u
RELEVO_ALTURA = 0.15
RELEVO_LADO = 0.30
RELEVO_PASO_HUECO = HUECO_C / RELEVO_PIEZAS  # las cinco piezas llenan el hueco de C
RELEVO_ENTRADA = 2.5  # metros delante del pórtico desde donde la pieza entra de frente
# Tercer tiempo del plano 4 vertical: fotograma y pieza que está llegando en él.
FOTOGRAMA_LLEGADA = 461
PIEZA_QUE_LLEGA = 2


# ---------------------------------------------------------------- utilidades

def suavizar(t):
    """Mezcla suave 0..1 con velocidad nula en los extremos."""
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def mezclar(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def restar(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def punto(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cruz(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def norma(a):
    return math.sqrt(punto(a, a))


def unitario(a):
    n = norma(a)
    if n == 0.0:
        raise ValueError("vector nulo")
    return (a[0] / n, a[1] / n, a[2] / n)


def _entre_claves(claves, fotograma):
    """Devuelve (valor_a, valor_b, t suavizado) para un fotograma (admite decimales)."""
    if fotograma <= claves[0][0]:
        return claves[0][1], claves[0][1], 0.0
    for (fa, va), (fb, vb) in zip(claves, claves[1:]):
        if fotograma <= fb:
            return va, vb, suavizar((fotograma - fa) / float(fb - fa))
    return claves[-1][1], claves[-1][1], 0.0


# ------------------------------------------------------------------- cámara

def recorrido(fotograma):
    """u de 0 a 1."""
    return fotograma / float(FOTOGRAMA_FINAL)


def polares(fotograma):
    """(azimut en grados, radio, altura) de la cámara."""
    u = recorrido(fotograma)
    return (
        AZIMUT_INICIAL + GIRO_TOTAL * u,
        RADIO_INICIAL + (RADIO_FINAL - RADIO_INICIAL) * u,
        ALTURA_INICIAL + (ALTURA_FINAL - ALTURA_INICIAL) * u,
    )


def posicion(fotograma):
    azimut, radio, altura = polares(fotograma)
    a = math.radians(azimut)
    return (radio * math.cos(a), radio * math.sin(a), altura)


def mira(formato, fotograma):
    a, b, t = _entre_claves(MIRA[formato], fotograma)
    return mezclar(a, b, t)


def lado_vertical_mm(formato):
    ancho, alto = FORMATOS[formato]
    return LADO_LARGO_MM if alto >= ancho else LADO_LARGO_MM * alto / float(ancho)


def campo_de_focal(formato, focal_mm):
    """Campo de visión vertical en grados."""
    return math.degrees(2.0 * math.atan(lado_vertical_mm(formato) / (2.0 * focal_mm)))


def focal_de_campo(formato, campo_grados):
    return lado_vertical_mm(formato) / (2.0 * math.tan(math.radians(campo_grados) / 2.0))


def campo_vertical(formato, fotograma):
    """Campo vertical en grados. Se interpola el campo, no la focal."""
    fa, fb, t = _entre_claves(FOCAL[formato], fotograma)
    ca, cb = campo_de_focal(formato, fa), campo_de_focal(formato, fb)
    return ca + (cb - ca) * t


def focal(formato, fotograma):
    return focal_de_campo(formato, campo_vertical(formato, fotograma))


def base(formato, fotograma):
    """(derecha, arriba, frente) de la cámara, unitarios. Sin alabeo: arriba del mundo = +Z."""
    frente = unitario(restar(mira(formato, fotograma), posicion(fotograma)))
    derecha = unitario(cruz(frente, (0.0, 0.0, 1.0)))
    arriba = cruz(derecha, frente)
    return derecha, arriba, frente


def cuaternion_de_base(derecha, arriba, frente):
    """Cuaternión (w, x, y, z) de una cámara que mira por -Z local con +Y arriba."""
    atras = (-frente[0], -frente[1], -frente[2])
    m00, m01, m02 = derecha[0], arriba[0], atras[0]
    m10, m11, m12 = derecha[1], arriba[1], atras[1]
    m20, m21, m22 = derecha[2], arriba[2], atras[2]
    traza = m00 + m11 + m22
    if traza > 0.0:
        s = math.sqrt(traza + 1.0) * 2.0
        w, x, y, z = 0.25 * s, (m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s
    elif m00 > m11 and m00 > m22:
        s = math.sqrt(1.0 + m00 - m11 - m22) * 2.0
        w, x, y, z = (m21 - m12) / s, 0.25 * s, (m01 + m10) / s, (m02 + m20) / s
    elif m11 > m22:
        s = math.sqrt(1.0 + m11 - m00 - m22) * 2.0
        w, x, y, z = (m02 - m20) / s, (m01 + m10) / s, 0.25 * s, (m12 + m21) / s
    else:
        s = math.sqrt(1.0 + m22 - m00 - m11) * 2.0
        w, x, y, z = (m10 - m01) / s, (m02 + m20) / s, (m12 + m21) / s, 0.25 * s
    n = math.sqrt(w * w + x * x + y * y + z * z)
    return (w / n, x / n, y / n, z / n)


def orientacion(formato, fotograma):
    return cuaternion_de_base(*base(formato, fotograma))


def girar(q, v):
    """Aplica el cuaternión (w, x, y, z) al vector v."""
    w, x, y, z = q
    t = cruz((x, y, z), v)
    t = (2.0 * t[0], 2.0 * t[1], 2.0 * t[2])
    c = cruz((x, y, z), t)
    return (v[0] + w * t[0] + c[0], v[1] + w * t[1] + c[1], v[2] + w * t[2] + c[2])


def angulo_entre(a, b):
    """Ángulo en grados entre dos vectores."""
    c = punto(unitario(a), unitario(b))
    c = min(1.0, max(-1.0, c))
    if c > 0.9999:
        # Precisión para ángulos muy pequeños.
        return math.degrees(norma(cruz(unitario(a), unitario(b))))
    return math.degrees(math.acos(c))


def _proyectar(origen, derecha, arriba, frente, campo_grados, formato, p):
    """Proyección común. Devuelve (x, y, profundidad), o None si el punto no está
    delante del plano cercano: detrás de la cámara no hay posición en pantalla,
    y dividir por una profundidad nula o negativa daría un número sin sentido."""
    v = restar(p, origen)
    profundidad = punto(v, frente)
    if not profundidad >= PLANO_CERCANO:  # también descarta NaN
        return None
    ancho, alto = FORMATOS[formato]
    tv = math.tan(math.radians(campo_grados) / 2.0)
    th = tv * ancho / float(alto)
    return (punto(v, derecha) / (profundidad * th), punto(v, arriba) / (profundidad * tv), profundidad)


def proyectar(formato, fotograma, p):
    """Proyecta un punto del mundo con la cámara de la fórmula. Devuelve
    (x, y, profundidad) con x e y en -1..1 dentro del encuadre (x a la derecha,
    y hacia arriba), o None si el punto queda detrás de la cámara."""
    derecha, arriba, frente = base(formato, fotograma)
    return _proyectar(posicion(fotograma), derecha, arriba, frente,
                      campo_vertical(formato, fotograma), formato, p)


def proyectar_con(posicion_camara, cuaternion, campo_grados, formato, p):
    """Como proyectar(), pero con una cámara dada (por ejemplo la de camaras.json)."""
    return _proyectar(posicion_camara, girar(cuaternion, (1.0, 0.0, 0.0)),
                      girar(cuaternion, (0.0, 1.0, 0.0)), girar(cuaternion, (0.0, 0.0, -1.0)),
                      campo_grados, formato, p)


def envolvente(proyecciones):
    """(x mínimo, x máximo, y mínimo, y máximo) de varias proyecciones, o None
    si alguna quedó detrás de la cámara."""
    if not proyecciones or any(pr is None for pr in proyecciones):
        return None
    xs = [pr[0] for pr in proyecciones]
    ys = [pr[1] for pr in proyecciones]
    return (min(xs), max(xs), min(ys), max(ys))


# ------------------------------------------------------------------- escena

def centro_mundo(nombre):
    a = math.radians(AZIMUT_MUNDOS[nombre])
    return (RADIO_PROPIO[nombre] * math.cos(a), RADIO_PROPIO[nombre] * math.sin(a), 0.0)


def giro_mundo(nombre):
    """Giro en planta (grados) del eje X local de un mundo."""
    return AZIMUT_MUNDOS[nombre] + 90.0 + GIRO_PROPIO[nombre]


def local_a_mundo(nombre, lx, ly, lz):
    """Coordenadas locales de un mundo. Sin giro propio: X tangente (sentido de
    giro de la cámara), Y hacia el centro. El giro propio rota ambos en planta."""
    a = math.radians(giro_mundo(nombre))
    cx, cy, _ = centro_mundo(nombre)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -math.sin(a), math.cos(a)
    return (cx + lx * tx + ly * nx, cy + lx * ty + ly * ny, lz)


def vertices_mundo(nombre):
    """Los ocho vértices de la caja que envuelve a un mundo."""
    mx, my = ANCHO_MUNDO / 2.0, FONDO_PROPIO[nombre] / 2.0
    return [local_a_mundo(nombre, sx * mx, sy * my, z)
            for sx in (-1.0, 1.0) for sy in (-1.0, 1.0) for z in (0.0, ALTO_MUNDO)]


def carril_relevo(indice):
    """X local, en C, del hueco de cada pieza. La primera va al fondo (el lado
    opuesto a aquel por el que llegan, a la derecha en pantalla en el plano 4) y
    las demás llenan hacia el lado de llegada: ninguna rebasa a otra, y las
    últimas encajan en el lado del pórtico que más tarda en salir de cuadro."""
    return (indice - (RELEVO_PIEZAS - 1) / 2.0) * RELEVO_PASO_HUECO


def hueco_relevo(indice):
    """Dónde encaja cada pieza del relevo: en fila dentro del hueco del pórtico C."""
    return local_a_mundo("C", carril_relevo(indice), 0.0, 0.0)


def esquinas_hueco():
    """Las cuatro esquinas del hueco del pórtico C, en su plano medio."""
    return [local_a_mundo("C", sx * HUECO_C / 2.0, 0.0, z)
            for sx in (-1.0, 1.0) for z in (0.0, ALTO_HUECO_C)]


def avance_relevo(indice, fotograma):
    """Fracción 0..1 del recorrido B -> núcleo -> C para la pieza indicada."""
    w = RELEVO_RITMO * (recorrido(fotograma) - recorrido(RELEVO_INICIO))
    return min(1.0, max(0.0, w - indice * RELEVO_SEPARACION))


def posicion_relevo(indice, fotograma):
    """De B al núcleo en recta; del núcleo a su hueco en C por una curva que
    termina perpendicular al pórtico, para entrar por el hueco y no por un pilar."""
    w = avance_relevo(indice, fotograma)
    if w <= 0.5:
        x, y, _ = mezclar(centro_mundo("B"), (0.0, 0.0, 0.0), w / 0.5)
    else:
        t = (w - 0.5) / 0.5
        s = 1.0 - t
        fin = hueco_relevo(indice)
        control = local_a_mundo("C", carril_relevo(indice), RELEVO_ENTRADA, 0.0)
        x = 2.0 * t * s * control[0] + t * t * fin[0]
        y = 2.0 * t * s * control[1] + t * t * fin[1]
    return (x, y, RELEVO_ALTURA)


# ------------------------------------------------------- piezas de cada mundo

def piezas_mundo(nombre):
    """Las piezas de un mundo, de la más cercana a la más lejana: lista de
    (disperso, asentado, giro inicial, fotograma de arranque). Sale de una
    semilla fija consumida siempre en el mismo orden (A, B, C)."""
    azar = random.Random(SEMILLA_PIEZAS)
    paso = LADO_PIEZA + 0.02
    for mundo in ("A", "B", "C"):
        cx, cy, _ = centro_mundo(mundo)
        datos = []
        for i in range(PIEZAS_POR_MUNDO):
            angulo = azar.uniform(0.0, 2.0 * math.pi)
            dist = azar.uniform(*DISPERSION)
            giro_inicial = azar.uniform(0.0, math.pi)
            disperso = (cx + dist * math.cos(angulo), cy + dist * math.sin(angulo), LADO_PIEZA / 2.0)
            asentado = local_a_mundo(
                mundo,
                (i % 6 - 2.5) * paso,
                -(FONDO_PROPIO[mundo] / 2.0 + 0.25) - (i // 6) * paso,
                LADO_PIEZA / 2.0,
            )
            datos.append((dist, disperso, asentado, giro_inicial))
        if mundo != nombre:
            continue
        datos.sort(key=lambda d: d[0])  # las cercanas llegan primero
        inicio, fin = ASIENTO[mundo]
        duracion = duracion_asiento(mundo)
        return [(disperso, asentado, giro_inicial,
                 inicio + int(round((fin - inicio - duracion) * orden / float(PIEZAS_POR_MUNDO - 1))))
                for orden, (_dist, disperso, asentado, giro_inicial) in enumerate(datos)]
    raise KeyError(nombre)


def duracion_asiento(nombre):
    inicio, fin = ASIENTO[nombre]
    return (fin - inicio) // 2


def estado_pieza(nombre, pieza, fotograma):
    """(posición, giro en planta en radianes) de una pieza de piezas_mundo()."""
    disperso, asentado, giro_inicial, arranque = pieza
    t = suavizar((fotograma - arranque) / float(duracion_asiento(nombre)))
    giro_final = math.radians(giro_mundo(nombre))
    return mezclar(disperso, asentado, t), giro_inicial + (giro_final - giro_inicial) * t


# -------------------------------------------------------------------- despeje

def distancia_a_mundo(nombre, p):
    """Distancia (m) de un punto a la caja que envuelve a un mundo."""
    mx, my = ANCHO_MUNDO / 2.0, FONDO_PROPIO[nombre] / 2.0
    a = math.radians(giro_mundo(nombre))
    cx, cy, _ = centro_mundo(nombre)
    lx = (p[0] - cx) * math.cos(a) + (p[1] - cy) * math.sin(a)
    ly = -(p[0] - cx) * math.sin(a) + (p[1] - cy) * math.cos(a)
    return math.sqrt(max(0.0, abs(lx) - mx) ** 2 + max(0.0, abs(ly) - my) ** 2
                     + max(0.0, p[2] - ALTO_MUNDO, -p[2]) ** 2)


_PIEZAS = {}


def despeje(posicion_camara, fotograma):
    """Menor distancia (m) de una cámara a cualquier volumen de la escena en un
    fotograma, y el nombre de ese volumen. Mundos: su caja envolvente, exacta.
    Núcleo y piezas: una esfera que los contiene, así que la distancia nunca se
    sobrestima. El suelo no cuenta: es un plano, no un volumen."""
    if not _PIEZAS:
        for nombre in ("A", "B", "C"):
            _PIEZAS[nombre] = piezas_mundo(nombre)
    candidatos = [(norma(restar(posicion_camara, NUCLEO)) - NUCLEO_MEDIO_ALTO, "núcleo")]
    for nombre in ("A", "B", "C"):
        candidatos.append((distancia_a_mundo(nombre, posicion_camara), "Mundo %s" % nombre))
        radio = LADO_PIEZA * math.sqrt(3.0) / 2.0
        for orden, pieza in enumerate(_PIEZAS[nombre]):
            centro, _giro = estado_pieza(nombre, pieza, fotograma)
            candidatos.append((norma(restar(posicion_camara, centro)) - radio,
                               "pieza %d del Mundo %s" % (orden, nombre)))
    radio = RELEVO_LADO * math.sqrt(3.0) / 2.0
    for i in range(RELEVO_PIEZAS):
        candidatos.append((norma(restar(posicion_camara, posicion_relevo(i, fotograma))) - radio,
                           "pieza %d del relevo" % i))
    return min(candidatos)


def despeje_minimo():
    """(distancia, volumen, fotograma) del punto más estrecho de la fórmula."""
    mejor = (float("inf"), "", 0)
    for f in range(FOTOGRAMA_FINAL + 1):
        d, nombre = despeje(posicion(f), f)
        if d < mejor[0]:
            mejor = (d, nombre, f)
    return mejor
