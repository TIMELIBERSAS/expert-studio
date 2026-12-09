"""Verifica las cámaras exportadas del Laboratorio 0 contra la fórmula.

Python puro (sin bpy). Uso:

    python3 verificar.py [--json camaras.json] [--glb camaras.glb] [--sin-glb]

Sale con 0 si todo está dentro de tolerancia y con 1 si algo falla o falta.

Qué comprueba:
  A. camaras.json (lo que Blender evaluó) contra la tabla literal de anclas.
  B. camaras.json, todos los fotogramas, contra trayectoria.py.
  C. Invariantes: sin alabeo, giro siempre en el mismo sentido, H y V comparten posición.
  D. Protagonista en cuadro en cada ancla y apoyo, por proyección.
  E. camaras.glb (el archivo que consumiría el navegador): posición y orientación
     en las muestras, y error de interpolación ENTRE muestras, que es la hipótesis
     de 06-trayectorias-de-camara.md §6.2.
  F. Llegada a C en vertical (fotograma 461), con la cámara de camaras.json:
     el pórtico entero, su hueco y la pieza que llega caen dentro del cuadro.
  G. Despeje: con las posiciones de camaras.json, la cámara nunca está a menos
     de 1,5 m de ningún volumen (núcleo, mundos, sus piezas y las del relevo),
     en ningún fotograma y en los dos formatos.

Un punto detrás de la cámara no tiene posición en pantalla: se informa como
«fuera de cuadro», nunca como número.
"""

import argparse
import json
import math
import os
import struct
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)

import trayectoria as T  # noqa: E402

# ------------------------------------------------------------- tolerancias
TOL_POSICION_M = 1e-4        # JSON contra fórmula
TOL_ORIENTACION_GRADOS = 0.01
TOL_CAMPO_GRADOS = 0.01
TOL_TABLA_M = 0.01           # la tabla del documento está redondeada a 1 cm
TOL_TABLA_CAMPO = 0.06       # y los campos a 0,1 grados
TOL_ALABEO = 1e-4            # componente Z del vector derecha
TOL_GLB_POSICION_M = 1e-3    # 1 mm, también entre muestras
TOL_GLB_ORIENTACION = 0.01   # grados, en las muestras
# Entre muestras la orientación se juzga en píxeles: lo que importa es si se ve.
# Referencia: 1920 px en el lado largo del encuadre.
TOL_GLB_ENTRE_MUESTRAS_PX = 0.5
ALTO_REFERENCIA_PX = {"16x9": 1080, "9x16": 1920}
TOL_GLB_LENTE_RAD = 1e-4
MARGEN_ENCUADRE = 0.92       # 8 % de margen por lado (|x|, |y| <= 0,92)
MAX_OBLICUIDAD_GRADOS = 30.0     # pórtico C visto desde la cámara en la llegada
MAX_DISTANCIA_LLEGADA_M = 1.0    # la pieza que llega, respecto de su hueco

# Tabla literal de 06-trayectorias-de-camara.md (independiente de trayectoria.py).
TABLA_POSICION = {
    0: (15.59, -9.00, 4.20),
    144: (10.78, 10.78, 3.50),
    288: (-6.25, 10.83, 2.80),
    432: (-9.42, -2.52, 2.10),
    576: (0.00, -7.00, 1.40),
}
TABLA_CAMPO = {
    "16x9": {0: 45.8, 144: 32.3, 288: 28.4, 432: 45.8, 576: 16.5},
    "9x16": {0: 73.7, 144: 54.4, 288: 54.4, 432: 73.7, 576: 28.8},
}

# Qué debe estar en cuadro en cada ancla o apoyo: (formato, fotograma) -> puntos.
B = T.centro_mundo("B")
C = T.centro_mundo("C")
A = T.centro_mundo("A")
ALTO_MEDIO = T.ALTO_MUNDO / 2.0


def _centro(m):
    return (m[0], m[1], ALTO_MEDIO)


EN_CUADRO = {
    ("16x9", 0): {"núcleo": T.NUCLEO},
    ("16x9", 144): {"Mundo A": _centro(A), "núcleo": T.NUCLEO},
    ("16x9", 288): {"Mundo B": _centro(B)},
    ("16x9", 432): {"núcleo": T.NUCLEO, "pieza 0 del relevo": None, "pieza 4 del relevo": None},
    ("16x9", 576): {"núcleo": T.NUCLEO},
    ("9x16", 0): {"núcleo": T.NUCLEO},
    ("9x16", 144): {"Mundo A": _centro(A)},
    ("9x16", 288): {"Mundo B": _centro(B)},
    ("9x16", 380): {"Mundo B (origen)": _centro(B), "núcleo": T.NUCLEO},
    ("9x16", 432): {"núcleo": T.NUCLEO},
    # Tercer tiempo: la pieza que llega, su destino y el núcleo, que sigue en
    # cuadro (07-adaptacion-movil.md §5). El pórtico entero se comprueba aparte,
    # con la cámara exportada (sección F).
    ("9x16", 461): {"Mundo C (destino)": _centro(C), "núcleo": T.NUCLEO,
                    "pieza %d del relevo" % T.PIEZA_QUE_LLEGA: None},
    ("9x16", 576): {"núcleo": T.NUCLEO},
}
FUERA = "fuera de cuadro (detrás de la cámara)"


def texto_punto(proyeccion):
    """Posición en pantalla de una proyección de trayectoria.py, para informar."""
    return FUERA if proyeccion is None else "x %+.2f, y %+.2f" % proyeccion[:2]


def texto_caja(envolvente):
    """Lo mismo para la envolvente de varios puntos (trayectoria.envolvente)."""
    return FUERA if envolvente is None else "x %+.2f a %+.2f, y %+.2f a %+.2f" % envolvente
# En el apoyo de salida el centro de B puede quedar cortado por el borde: se
# exige que entre en cuadro su borde interior, no su centro.
MARGEN_PROPIO = {("9x16", 380, "Mundo B (origen)"): 1.0}


class Informe:
    def __init__(self):
        self.fallos = []
        self.lineas = []

    def ok(self, texto):
        self.lineas.append("  bien   " + texto)

    def fallo(self, texto):
        self.fallos.append(texto)
        self.lineas.append("  FALLO  " + texto)

    def nota(self, texto):
        self.lineas.append("  nota   " + texto)

    def titulo(self, texto):
        self.lineas.append("")
        self.lineas.append(texto)

    def medir(self, nombre, valor, tolerancia, unidad):
        texto = "%s: máximo %.3g %s (tolerancia %.3g)" % (nombre, valor, unidad, tolerancia)
        if valor <= tolerancia:
            self.ok(texto)
        else:
            self.fallo(texto)


def distancia(a, b):
    return T.norma(T.restar(a, b))


def angulo_orientacion(q, formato, fotograma):
    """Mayor ángulo (grados) entre los ejes de la cámara dados por q y los de la fórmula."""
    derecha, arriba, frente = T.base(formato, fotograma)
    frente_q = T.girar(q, (0.0, 0.0, -1.0))
    arriba_q = T.girar(q, (0.0, 1.0, 0.0))
    return max(T.angulo_entre(frente_q, frente), T.angulo_entre(arriba_q, arriba))


# ----------------------------------------------------------------- JSON

def verificar_json(ruta, inf):
    inf.titulo("A-C. %s" % os.path.basename(ruta))
    with open(ruta, "r", encoding="utf-8") as f:
        datos = json.load(f)

    if datos.get("fps") != T.FPS or datos.get("fotograma_final") != T.FOTOGRAMA_FINAL:
        inf.fallo("fps o fotograma final distintos de %d y %d" % (T.FPS, T.FOTOGRAMA_FINAL))

    posiciones = {}
    for formato in ("16x9", "9x16"):
        bloque = datos.get("formatos", {}).get(formato)
        if bloque is None:
            inf.fallo("falta el formato %s" % formato)
            continue

        # A. Anclas contra la tabla literal.
        anclas = bloque.get("anclas", [])
        if [a.get("fotograma") for a in anclas] != [f for _, f in T.ANCLAS]:
            inf.fallo("%s: las anclas no están en los fotogramas esperados" % formato)
        peor_tabla, peor_campo_tabla = 0.0, 0.0
        for a in anclas:
            fot = a["fotograma"]
            if fot not in TABLA_POSICION:
                continue
            if abs(a["segundo"] - fot / float(T.FPS)) > 1e-6:
                inf.fallo("%s fotograma %d: segundo %.4f no es fotograma / %d" % (formato, fot, a["segundo"], T.FPS))
            peor_tabla = max(peor_tabla, distancia(a["posicion"], TABLA_POSICION[fot]))
            peor_campo_tabla = max(peor_campo_tabla, abs(a["campo_vertical_grados"] - TABLA_CAMPO[formato][fot]))
        inf.medir("%s anclas contra la tabla del documento, posición" % formato, peor_tabla, TOL_TABLA_M, "m")
        inf.medir("%s anclas contra la tabla del documento, campo" % formato, peor_campo_tabla, TOL_TABLA_CAMPO, "grados")

        # B. Todos los fotogramas contra la fórmula.
        cuadros = bloque.get("fotogramas", [])
        if len(cuadros) != T.FOTOGRAMA_FINAL + 1:
            inf.fallo("%s: %d fotogramas, se esperaban %d" % (formato, len(cuadros), T.FOTOGRAMA_FINAL + 1))
        peor_p = peor_q = peor_c = peor_alabeo = 0.0
        azimut_previo = None
        giro_bien = True
        for c in cuadros:
            fot = c["f"]
            peor_p = max(peor_p, distancia(c["p"], T.posicion(fot)))
            peor_q = max(peor_q, angulo_orientacion(c["q"], formato, fot))
            peor_c = max(peor_c, abs(c["campo"] - T.campo_vertical(formato, fot)))
            peor_alabeo = max(peor_alabeo, abs(T.girar(c["q"], (1.0, 0.0, 0.0))[2]))
            azimut = math.degrees(math.atan2(c["p"][1], c["p"][0]))
            if azimut_previo is not None:
                paso = (azimut - azimut_previo + 180.0) % 360.0 - 180.0
                if paso <= 0.0:
                    giro_bien = False
            azimut_previo = azimut
            posiciones.setdefault(fot, {})[formato] = c["p"]
        inf.medir("%s posición contra la fórmula" % formato, peor_p, TOL_POSICION_M, "m")
        inf.medir("%s orientación contra la fórmula" % formato, peor_q, TOL_ORIENTACION_GRADOS, "grados")
        inf.medir("%s campo vertical contra la fórmula" % formato, peor_c, TOL_CAMPO_GRADOS, "grados")
        inf.medir("%s alabeo (Z del eje derecho)" % formato, peor_alabeo, TOL_ALABEO, "")
        if giro_bien:
            inf.ok("%s: el giro no cambia de sentido" % formato)
        else:
            inf.fallo("%s: el giro cambia de sentido o se detiene" % formato)

    # C. H y V comparten posición.
    peor = 0.0
    for fot, por_formato in posiciones.items():
        if len(por_formato) == 2:
            peor = max(peor, distancia(por_formato["16x9"], por_formato["9x16"]))
    inf.medir("horizontal y vertical comparten posición", peor, TOL_POSICION_M, "m")

    verificar_llegada(datos, inf)
    verificar_despeje(datos, inf)


def verificar_llegada(datos, inf):
    """F. Tercer tiempo del plano 4 vertical, con la cámara exportada y no con la
    fórmula: el pórtico C entero, su hueco y la pieza que llega caen en cuadro."""
    fot = T.FOTOGRAMA_LLEGADA
    inf.titulo("F. Llegada a C en 9x16, fotograma %d (cámara de camaras.json)" % fot)
    cuadros = datos.get("formatos", {}).get("9x16", {}).get("fotogramas", [])
    camara = next((c for c in cuadros if c.get("f") == fot), None)
    if camara is None:
        inf.fallo("camaras.json no trae el fotograma %d en 9x16" % fot)
        return
    grupos = [
        ("vértices extremos del Mundo C", T.vertices_mundo("C")),
        ("esquinas del hueco del pórtico", T.esquinas_hueco()),
        ("pieza %d, que llega" % T.PIEZA_QUE_LLEGA, [T.posicion_relevo(T.PIEZA_QUE_LLEGA, fot)]),
        ("hueco de la pieza %d" % T.PIEZA_QUE_LLEGA, [T.hueco_relevo(T.PIEZA_QUE_LLEGA)]),
    ]
    for nombre, puntos in grupos:
        caja = T.envolvente([T.proyectar_con(camara["p"], camara["q"], camara["campo"], "9x16", p)
                             for p in puntos])
        texto = "%s: %s" % (nombre, texto_caja(caja))
        if caja is not None and max(abs(v) for v in caja) <= MARGEN_ENCUADRE:
            inf.ok(texto)
        elif caja is None:
            inf.fallo(texto)
        else:
            inf.fallo(texto + " (fuera del margen %.2f)" % MARGEN_ENCUADRE)
    # El pórtico tiene que verse de frente lo bastante para que se lea el hueco.
    centro = T.centro_mundo("C")
    hacia_camara = (camara["p"][0] - centro[0], camara["p"][1] - centro[1], 0.0)
    normal = T.restar(T.local_a_mundo("C", 0.0, 1.0, 0.0), centro)
    oblicuidad = T.angulo_entre(hacia_camara, normal)
    inf.medir("oblicuidad del pórtico respecto de la cámara", oblicuidad, MAX_OBLICUIDAD_GRADOS, "grados")
    # Y la pieza que llega tiene que estar llegando: fuera aún, pero cerca.
    falta = distancia(T.posicion_relevo(T.PIEZA_QUE_LLEGA, fot), T.hueco_relevo(T.PIEZA_QUE_LLEGA))
    texto = "la pieza %d está a %.2f m de su hueco" % (T.PIEZA_QUE_LLEGA, falta)
    if T.FONDO_PROPIO["C"] / 2.0 < falta <= MAX_DISTANCIA_LLEGADA_M:
        inf.ok(texto)
    else:
        inf.fallo(texto + " (se esperaba entre %.2f y %.2f)" % (T.FONDO_PROPIO["C"] / 2.0, MAX_DISTANCIA_LLEGADA_M))


def verificar_despeje(datos, inf):
    """G. Con las posiciones exportadas, la cámara no se acerca a ningún volumen
    a menos de T.DESPEJE_MINIMO. Los volúmenes salen de trayectoria.py, que es
    con lo que blockout.py los construye; el suelo no cuenta (es un plano)."""
    inf.titulo("G. Despeje de la cámara respecto de los volúmenes (posiciones de camaras.json)")
    for formato in ("16x9", "9x16"):
        cuadros = datos.get("formatos", {}).get(formato, {}).get("fotogramas", [])
        if not cuadros:
            inf.fallo("%s: sin fotogramas para medir el despeje" % formato)
            continue
        minimo, volumen, fot = min(T.despeje(c["p"], c["f"]) + (c["f"],) for c in cuadros)
        texto = "%s: mínimo %.2f m (%s, fotograma %d) en %d fotogramas; se exige %.2f o más" % (
            formato, minimo, volumen, fot, len(cuadros), T.DESPEJE_MINIMO)
        if minimo >= T.DESPEJE_MINIMO:
            inf.ok(texto)
        else:
            inf.fallo(texto)


# ------------------------------------------------------- encuadre (fórmula)

def verificar_encuadre(inf):
    inf.titulo("D. Protagonista en cuadro (proyección con la fórmula)")
    for (formato, fot), puntos in sorted(EN_CUADRO.items()):
        for nombre, p in puntos.items():
            if p is None:
                indice = int(nombre.split()[1])
                p = T.posicion_relevo(indice, fot)
            proyeccion = T.proyectar(formato, fot, p)
            margen = MARGEN_PROPIO.get((formato, fot, nombre), MARGEN_ENCUADRE)
            texto = "%s fotograma %3d, %s: %s" % (formato, fot, nombre, texto_punto(proyeccion))
            if proyeccion is None:
                inf.fallo(texto)
            elif abs(proyeccion[0]) <= margen and abs(proyeccion[1]) <= margen:
                inf.ok(texto)
            else:
                inf.fallo(texto + " (fuera del margen %.2f)" % margen)


# ------------------------------------------------------------------ GLB

class Glb:
    TIPOS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}

    def __init__(self, ruta):
        with open(ruta, "rb") as f:
            crudo = f.read()
        magia, version, total = struct.unpack_from("<4sII", crudo, 0)
        if magia != b"glTF" or version != 2:
            raise ValueError("no es un GLB versión 2")
        pos = 12
        self.json = None
        self.bin = b""
        while pos + 8 <= min(total, len(crudo)):
            largo, tipo = struct.unpack_from("<I4s", crudo, pos)
            cuerpo = crudo[pos + 8:pos + 8 + largo]
            if tipo == b"JSON":
                self.json = json.loads(cuerpo.decode("utf-8"))
            elif tipo == b"BIN\x00":
                self.bin = cuerpo
            pos += 8 + largo
        if self.json is None:
            raise ValueError("GLB sin bloque JSON")
        self.nodos = self.json.get("nodes", [])
        self.padre = {}
        for i, n in enumerate(self.nodos):
            for h in n.get("children", []):
                self.padre[h] = i

    def accesor(self, indice):
        a = self.json["accessors"][indice]
        if a["componentType"] != 5126:
            raise ValueError("accesor %d no es de coma flotante" % indice)
        n = self.TIPOS[a["type"]]
        vista = self.json["bufferViews"][a["bufferView"]]
        inicio = vista.get("byteOffset", 0) + a.get("byteOffset", 0)
        paso = vista.get("byteStride", 4 * n)
        salida = []
        for i in range(a["count"]):
            valores = struct.unpack_from("<%df" % n, self.bin, inicio + i * paso)
            salida.append(valores[0] if n == 1 else valores)
        return salida

    def nodo(self, nombre):
        for i, n in enumerate(self.nodos):
            if n.get("name") == nombre:
                return i
        return None

    def nodo_con_camara(self, indice):
        if "camera" in self.nodos[indice]:
            return indice
        for h in self.nodos[indice].get("children", []):
            if "camera" in self.nodos[h]:
                return h
        return None

    def canales(self):
        """{(nodo, propiedad): (tiempos, valores, interpolación)}"""
        salida = {}
        for anim in self.json.get("animations", []):
            for canal in anim.get("channels", []):
                destino = canal.get("target", {})
                if "node" not in destino:
                    continue
                m = anim["samplers"][canal["sampler"]]
                salida[(destino["node"], destino["path"])] = (
                    self.accesor(m["input"]),
                    self.accesor(m["output"]),
                    m.get("interpolation", "LINEAR"),
                )
        return salida


def _lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def _slerp(a, b, t):
    """Interpolación esférica de cuaterniones (x, y, z, w) como en glTF."""
    d = sum(x * y for x, y in zip(a, b))
    if d < 0.0:
        b = tuple(-x for x in b)
        d = -d
    if 1.0 - d <= 1e-6:
        r = _lerp(a, b, t)
    else:
        ang = math.acos(min(1.0, d))
        s = math.sin(ang)
        ka, kb = math.sin((1.0 - t) * ang) / s, math.sin(t * ang) / s
        r = tuple(ka * x + kb * y for x, y in zip(a, b))
    n = math.sqrt(sum(x * x for x in r))
    return tuple(x / n for x in r)


def muestrear(canal, tiempo, rotacion=False):
    tiempos, valores, modo = canal
    if modo != "LINEAR":
        raise ValueError("interpolación %s no prevista; se esperaba LINEAR" % modo)
    if tiempo <= tiempos[0]:
        return tuple(valores[0])
    if tiempo >= tiempos[-1]:
        return tuple(valores[-1])
    lo, hi = 0, len(tiempos) - 1
    while hi - lo > 1:
        medio = (lo + hi) // 2
        if tiempos[medio] <= tiempo:
            lo = medio
        else:
            hi = medio
    t = (tiempo - tiempos[lo]) / (tiempos[hi] - tiempos[lo])
    return _slerp(valores[lo], valores[hi], t) if rotacion else _lerp(valores[lo], valores[hi], t)


def _q_mul(a, b):
    """Producto de cuaterniones (w, x, y, z)."""
    aw, ax, ay, az = a
    bw, bx, by, bz = b
    return (
        aw * bw - ax * bx - ay * by - az * bz,
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
    )


def a_gltf(v):
    """Vector de Blender (Z arriba) a glTF (Y arriba)."""
    return (v[0], v[2], -v[1])


def pose_mundo(glb, canales, indice, tiempo):
    """Posición y cuaternión (w, x, y, z) de un nodo en el mundo. Supone escala 1."""
    cadena = [indice]
    while cadena[-1] in glb.padre:
        cadena.append(glb.padre[cadena[-1]])
    p, q = (0.0, 0.0, 0.0), (1.0, 0.0, 0.0, 0.0)
    for i in cadena:  # del nodo hacia la raíz
        n = glb.nodos[i]
        if "matrix" in n:
            raise ValueError("el nodo %s usa matriz; se esperaba traslación y rotación" % n.get("name"))
        t = canales.get((i, "translation"))
        r = canales.get((i, "rotation"))
        tl = muestrear(t, tiempo) if t else tuple(n.get("translation", (0.0, 0.0, 0.0)))
        rx = muestrear(r, tiempo, True) if r else tuple(n.get("rotation", (0.0, 0.0, 0.0, 1.0)))
        ql = (rx[3], rx[0], rx[1], rx[2])
        girado = T.girar(ql, p)
        p = (girado[0] + tl[0], girado[1] + tl[1], girado[2] + tl[2])
        q = _q_mul(ql, q)
    return p, q


def verificar_glb(ruta, inf):
    inf.titulo("E. %s" % os.path.basename(ruta))
    glb = Glb(ruta)
    canales = glb.canales()
    animaciones = [a.get("name", "(sin nombre)") for a in glb.json.get("animations", [])]
    inf.nota("animaciones en el archivo: %s" % ", ".join(animaciones))
    if "materials" in glb.json or "meshes" in glb.json:
        inf.fallo("el archivo lleva mallas o materiales; solo debía llevar cámaras y vacíos")

    for numero, (_plano, fot) in enumerate(T.ANCLAS, start=1):
        nombre = "ANCLA_P%02d" % numero
        i = glb.nodo(nombre)
        if i is None:
            inf.fallo("falta el nodo %s" % nombre)
            continue
        p, _rotacion = pose_mundo(glb, canales, i, 0.0)
        d = distancia(p, a_gltf(T.posicion(fot)))
        if d > TOL_GLB_POSICION_M:
            inf.fallo("%s a %.4f m de su ancla" % (nombre, d))
    inf.ok("nodos de ancla revisados")

    en_muestra = [float(f) for f in range(0, T.FOTOGRAMA_FINAL + 1, 12)]
    entre_muestras = [f + 0.5 for f in range(0, T.FOTOGRAMA_FINAL, 7)]

    for formato in ("16x9", "9x16"):
        suf = T.SUFIJO[formato]
        nombre = "CAM_recorrido_%s" % suf
        i = glb.nodo(nombre)
        if i is None:
            inf.fallo("falta el nodo %s" % nombre)
            continue
        con_camara = glb.nodo_con_camara(i)
        if con_camara is None:
            inf.fallo("%s no lleva cámara" % nombre)
            continue
        canal_t = canales.get((i, "translation"))
        if canal_t is None or (i, "rotation") not in canales:
            inf.fallo("%s no tiene traslación y rotación animadas" % nombre)
            continue
        tiempos = canal_t[0]
        inf.nota("%s: %d muestras, de %.4f s a %.4f s" % (nombre, len(tiempos), tiempos[0], tiempos[-1]))
        esperado = T.FOTOGRAMA_FINAL / float(T.FPS)
        if abs(tiempos[0]) > 1e-4 or abs(tiempos[-1] - esperado) > 1e-4:
            inf.fallo("%s: el clip no va de 0 a %.1f s" % (nombre, esperado))
        if len(tiempos) != T.FOTOGRAMA_FINAL + 1:
            inf.nota("%s: se esperaban %d muestras; se evalúa igualmente el error entre ellas" % (nombre, T.FOTOGRAMA_FINAL + 1))

        for etiqueta, cuadros in (("en las muestras", en_muestra), ("ENTRE muestras", entre_muestras)):
            peor_p = peor_q = peor_px = 0.0
            for fot in cuadros:
                p, q = pose_mundo(glb, canales, con_camara, fot / float(T.FPS))
                peor_p = max(peor_p, distancia(p, a_gltf(T.posicion(fot))))
                _, arriba, frente = T.base(formato, fot)
                angulo = max(
                    T.angulo_entre(T.girar(q, (0.0, 0.0, -1.0)), a_gltf(frente)),
                    T.angulo_entre(T.girar(q, (0.0, 1.0, 0.0)), a_gltf(arriba)),
                )
                peor_q = max(peor_q, angulo)
                grados_por_px = T.campo_vertical(formato, fot) / ALTO_REFERENCIA_PX[formato]
                peor_px = max(peor_px, angulo / grados_por_px)
            inf.medir("%s posición %s" % (nombre, etiqueta), peor_p, TOL_GLB_POSICION_M, "m")
            if etiqueta == "en las muestras":
                inf.medir("%s orientación %s" % (nombre, etiqueta), peor_q, TOL_GLB_ORIENTACION, "grados")
            else:
                inf.nota("%s orientación %s: máximo %.3g grados" % (nombre, etiqueta, peor_q))
                inf.medir("%s orientación %s, en pantalla" % (nombre, etiqueta), peor_px, TOL_GLB_ENTRE_MUESTRAS_PX, "px")

        lente = glb.nodo("LENTE_%s" % suf)
        canal_l = canales.get((lente, "translation")) if lente is not None else None
        if canal_l is None:
            inf.fallo("falta el vacío LENTE_%s animado" % suf)
        else:
            peor = 0.0
            for fot in en_muestra:
                valor = muestrear(canal_l, fot / float(T.FPS))[0]
                peor = max(peor, abs(valor - math.radians(T.campo_vertical(formato, fot))))
            inf.medir("LENTE_%s (campo vertical en radianes, eje X)" % suf, peor, TOL_GLB_LENTE_RAD, "rad")


# ----------------------------------------------------------------- principal

def principal(argumentos=None):
    analizador = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    analizador.add_argument("--json", default=os.path.join(AQUI, "camaras.json"))
    analizador.add_argument("--glb", default=os.path.join(AQUI, "camaras.glb"))
    analizador.add_argument("--sin-glb", action="store_true", help="no revisar el GLB")
    opciones = analizador.parse_args(argumentos)

    inf = Informe()
    try:
        if os.path.exists(opciones.json):
            verificar_json(opciones.json, inf)
        else:
            inf.titulo("A-C.")
            inf.fallo("no existe %s" % opciones.json)
        verificar_encuadre(inf)
        if opciones.sin_glb:
            inf.titulo("E. GLB omitido a petición")
        elif os.path.exists(opciones.glb):
            verificar_glb(opciones.glb, inf)
        else:
            inf.titulo("E.")
            inf.fallo("no existe %s" % opciones.glb)
    except Exception as error:  # cualquier error de lectura es un fallo, no un cuelgue
        inf.fallo("error al verificar: %s: %s" % (type(error).__name__, error))

    print("\n".join(inf.lineas))
    print("")
    if inf.fallos:
        print("RESULTADO: FALLA (%d)" % len(inf.fallos))
        return 1
    print("RESULTADO: BIEN")
    return 0


if __name__ == "__main__":
    sys.exit(principal())
