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

# Escena fija.
NUCLEO = (0.0, 0.0, 1.0)
RADIO_MUNDOS = 6.0
AZIMUT_MUNDOS = {"A": 60.0, "B": 135.0, "C": 255.0}
ANCHO_MUNDO, ALTO_MUNDO, FONDO_MUNDO = 2.4, 1.6, 1.2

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
        (461, (0.87, -2.88, 1.01)),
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


def proyectar(formato, fotograma, p):
    """Proyecta un punto del mundo. Devuelve (x, y, profundidad) con x e y en -1..1
    dentro del encuadre (x a la derecha, y hacia arriba)."""
    derecha, arriba, frente = base(formato, fotograma)
    v = restar(p, posicion(fotograma))
    profundidad = punto(v, frente)
    ancho, alto = FORMATOS[formato]
    tv = math.tan(math.radians(campo_vertical(formato, fotograma)) / 2.0)
    th = tv * ancho / float(alto)
    return (
        punto(v, derecha) / (profundidad * th),
        punto(v, arriba) / (profundidad * tv),
        profundidad,
    )


# ------------------------------------------------------------------- escena

def centro_mundo(nombre):
    a = math.radians(AZIMUT_MUNDOS[nombre])
    return (RADIO_MUNDOS * math.cos(a), RADIO_MUNDOS * math.sin(a), 0.0)


def local_a_mundo(nombre, lx, ly, lz):
    """Coordenadas locales de un mundo: X tangente (sentido de giro), Y hacia el centro."""
    a = math.radians(AZIMUT_MUNDOS[nombre])
    cx, cy, _ = centro_mundo(nombre)
    tx, ty = -math.sin(a), math.cos(a)
    nx, ny = -math.cos(a), -math.sin(a)
    return (cx + lx * tx + ly * nx, cy + lx * ty + ly * ny, lz)


def avance_relevo(indice, fotograma):
    """Fracción 0..1 del recorrido B -> núcleo -> C para la pieza indicada."""
    w = RELEVO_RITMO * (recorrido(fotograma) - recorrido(RELEVO_INICIO))
    return min(1.0, max(0.0, w - indice * RELEVO_SEPARACION))


def posicion_relevo(indice, fotograma):
    w = avance_relevo(indice, fotograma)
    b, c = centro_mundo("B"), centro_mundo("C")
    if w <= 0.5:
        x, y, _ = mezclar(b, (0.0, 0.0, 0.0), w / 0.5)
    else:
        x, y, _ = mezclar((0.0, 0.0, 0.0), c, (w - 0.5) / 0.5)
    return (x, y, RELEVO_ALTURA)
