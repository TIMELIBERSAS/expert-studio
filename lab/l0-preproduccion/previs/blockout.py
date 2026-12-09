"""Blockout del Laboratorio 0: escena de cajas grises, cámaras y anclas.

Se ejecuta dentro de Blender, sin interfaz:

    blender -b --factory-startup --offline-mode --python-exit-code 1 \
        -P /work/previs/blockout.py -- --formato 16x9

Parte de una escena vacía y guarda blockout.blend junto a este script.
Determinista: sin red, sin complementos externos, sin texturas, semilla fija.
El archivo contiene siempre las dos cámaras (horizontal y vertical);
--formato solo decide cuál queda activa y con qué resolución.

Todo es provisional: tema sintético, sin isotipo ni signos de tiempo.
"""

import argparse
import math
import os
import random
import sys

import bpy

AQUI = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/work/previs"
sys.path.insert(0, AQUI)

import trayectoria as T  # noqa: E402

SALIDA = os.path.join(AQUI, "blockout.blend")
SEMILLA = 11

# Niveles de gris (documento 02, §5).
GRIS_PROTAGONISTA = 0.90
GRIS_NUCLEO = 0.45
GRIS_APAGADO = 0.20
GRIS_SUELO = 0.05
GRIS_FONDO = 0.015

PIEZAS_POR_MUNDO = 12
LADO_PIEZA = 0.25
LADO_RELEVO = 0.30

# Tramo en que se asienta cada mundo (fotogramas).
ASIENTO = {"A": (72, 216), "B": (216, 360), "C": (360, 504)}

# Gris de cada elemento: claves (fotograma, gris), lineal entre ellas.
# El saliente baja antes de que el entrante suba: se cruzan por debajo de la mitad.
LUZ = {
    "NUCLEO": [(0, GRIS_PROTAGONISTA), (52, GRIS_PROTAGONISTA), (86, GRIS_NUCLEO),
               (490, GRIS_NUCLEO), (536, GRIS_PROTAGONISTA), (576, GRIS_PROTAGONISTA)],
    "A": [(0, GRIS_APAGADO), (64, GRIS_APAGADO), (98, GRIS_PROTAGONISTA),
          (190, GRIS_PROTAGONISTA), (225, GRIS_APAGADO), (576, GRIS_APAGADO)],
    "B": [(0, GRIS_APAGADO), (207, GRIS_APAGADO), (242, GRIS_PROTAGONISTA),
          (334, GRIS_PROTAGONISTA), (369, GRIS_APAGADO), (576, GRIS_APAGADO)],
    "C": [(0, GRIS_APAGADO), (576, GRIS_APAGADO)],
    "RELEVO": [(0, GRIS_PROTAGONISTA), (504, GRIS_PROTAGONISTA), (540, GRIS_APAGADO),
               (576, GRIS_APAGADO)],
}


def argumentos():
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    analizador = argparse.ArgumentParser(prog="blockout.py")
    analizador.add_argument("--formato", choices=sorted(T.FORMATOS), default="16x9")
    return analizador.parse_args(resto)


# ------------------------------------------------------------------ escena

def escena_vacia():
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    except Exception as error:  # se limpia a mano si el operador no está disponible
        print("aviso: read_factory_settings no disponible (%s); se vacía a mano" % error)
    for coleccion in (bpy.data.objects, bpy.data.meshes, bpy.data.cameras,
                      bpy.data.lights, bpy.data.materials):
        for bloque in list(coleccion):
            coleccion.remove(bloque)
    escena = bpy.context.scene
    escena.name = "recorrido"
    escena.frame_start = 0
    escena.frame_end = T.FOTOGRAMA_FINAL
    escena.render.fps = T.FPS
    escena.render.fps_base = 1.0
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
        bpy.context.preferences.filepaths.save_version = 0
    except Exception as error:
        print("aviso: no se pudieron fijar preferencias (%s)" % error)
    try:
        escena.view_settings.view_transform = "Standard"
    except Exception as error:
        print("aviso: transformación de vista por defecto (%s)" % error)
    return escena


def malla(nombre, vertices, caras):
    m = bpy.data.meshes.new(nombre)
    m.from_pydata(vertices, [], caras)
    m.update()
    return m


def malla_cubo():
    v = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5),
         (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
    c = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return malla("M_cubo", v, c)


def malla_rombo(radio, medio_alto):
    v = [(radio, 0, 0), (-radio, 0, 0), (0, radio, 0), (0, -radio, 0),
         (0, 0, medio_alto), (0, 0, -medio_alto)]
    c = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    return malla("M_rombo", v, c)


def malla_suelo(medio_lado):
    v = [(-medio_lado, -medio_lado, 0), (medio_lado, -medio_lado, 0),
         (medio_lado, medio_lado, 0), (-medio_lado, medio_lado, 0)]
    return malla("M_suelo", v, [(0, 1, 2, 3)])


def material_gris():
    """Un solo material: el gris sale del color del objeto, que es lo que se anima."""
    mat = bpy.data.materials.new("MAT_gris_objeto")
    try:
        mat.use_nodes = True
        nodos, enlaces = mat.node_tree.nodes, mat.node_tree.links
        nodos.clear()
        info = nodos.new("ShaderNodeObjectInfo")
        difuso = nodos.new("ShaderNodeBsdfDiffuse")
        salida = nodos.new("ShaderNodeOutputMaterial")
        enlaces.new(info.outputs["Color"], difuso.inputs["Color"])
        enlaces.new(difuso.outputs["BSDF"], salida.inputs["Surface"])
    except Exception as error:
        print("aviso: material sin nodos (%s); Workbench usa igualmente el color del objeto" % error)
    return mat


def objeto(escena, nombre, datos, material=None, gris=None):
    obj = bpy.data.objects.new(nombre, datos)
    escena.collection.objects.link(obj)
    if material is not None and datos is not None and hasattr(datos, "materials"):
        if len(datos.materials) == 0:
            datos.materials.append(material)
    if gris is not None:
        obj.color = (gris, gris, gris, 1.0)
    return obj


def clave(bloque, propiedad, fotograma):
    bloque.keyframe_insert(data_path=propiedad, frame=fotograma)


def animar_gris(obj, claves):
    for fotograma, gris in claves:
        obj.color = (gris, gris, gris, 1.0)
        clave(obj, "color", fotograma)


def luces_y_fondo(escena):
    mundo = bpy.data.worlds.new("MUNDO_fondo")
    escena.world = mundo
    mundo.color = (GRIS_FONDO, GRIS_FONDO, GRIS_FONDO)
    try:
        mundo.use_nodes = True
        fondo = mundo.node_tree.nodes.get("Background")
        if fondo is not None:
            fondo.inputs[0].default_value = (GRIS_FONDO, GRIS_FONDO, GRIS_FONDO, 1.0)
            fondo.inputs[1].default_value = 1.0
    except Exception as error:
        print("aviso: fondo sin nodos (%s)" % error)
    # Tres soles repartidos en planta: la jerarquía de gris no depende de
    # desde dónde mire la cámara. Workbench los ignora y usa su luz de estudio.
    for n, (azimut, energia) in enumerate(((20.0, 2.5), (140.0, 1.6), (260.0, 1.2))):
        luz = bpy.data.lights.new("LUZ_sol_%d" % n, "SUN")
        luz.energy = energia
        sol = objeto(escena, "LUZ_sol_%d" % n, luz)
        sol.rotation_euler = (math.radians(50.0), 0.0, math.radians(azimut))


def construir_mundo(escena, nombre, cubo, material):
    """Cajas de un mundo, en coordenadas locales (X tangente, Y hacia el centro)."""
    w, h, d = T.ANCHO_MUNDO, T.ALTO_MUNDO, T.FONDO_MUNDO
    if nombre == "A":    # escalonado
        cajas = [((0.0, h / 6), (w, h / 3)), ((-w / 6, h / 2), (2 * w / 3, h / 3)),
                 ((-w / 3, 5 * h / 6), (w / 3, h / 3))]
    elif nombre == "B":  # torre sobre base
        cajas = [((0.0, 0.15 * h), (w, 0.30 * h)), ((0.30 * w, 0.65 * h), (0.30 * w, 0.70 * h))]
    else:                # pórtico
        cajas = [((-0.39 * w, h / 2), (0.22 * w, h)), ((0.39 * w, h / 2), (0.22 * w, h)),
                 ((0.0, 0.875 * h), (0.56 * w, 0.25 * h))]
    giro = math.radians(T.AZIMUT_MUNDOS[nombre] + 90.0)
    partes = []
    for n, ((lx, lz), (ancho, alto)) in enumerate(cajas):
        obj = objeto(escena, "MUNDO_%s_%d" % (nombre, n), cubo, material, GRIS_APAGADO)
        obj.location = T.local_a_mundo(nombre, lx, 0.0, lz)
        obj.rotation_euler = (0.0, 0.0, giro)
        obj.scale = (ancho, d, alto)
        animar_gris(obj, LUZ[nombre])
        partes.append(obj)
    return partes


def construir_piezas(escena, nombre, cubo, material, azar):
    """Piezas que pasan de dispersas a asentadas en fila al pie del mundo."""
    inicio, fin = ASIENTO[nombre]
    cx, cy, _ = T.centro_mundo(nombre)
    giro_final = math.radians(T.AZIMUT_MUNDOS[nombre] + 90.0)
    datos = []
    for i in range(PIEZAS_POR_MUNDO):
        angulo = azar.uniform(0.0, 2.0 * math.pi)
        dist = azar.uniform(1.8, 3.8)
        disperso = (cx + dist * math.cos(angulo), cy + dist * math.sin(angulo), LADO_PIEZA / 2)
        asentado = T.local_a_mundo(
            nombre,
            (i % 6 - 2.5) * (LADO_PIEZA + 0.02),
            -(T.FONDO_MUNDO / 2 + 0.25) - (i // 6) * (LADO_PIEZA + 0.02),
            LADO_PIEZA / 2,
        )
        datos.append((dist, disperso, asentado, azar.uniform(0.0, math.pi)))
    datos.sort(key=lambda d: d[0])  # las cercanas llegan primero
    duracion = (fin - inicio) // 2
    for orden, (_dist, disperso, asentado, giro_inicial) in enumerate(datos):
        obj = objeto(escena, "PIEZA_%s_%02d" % (nombre, orden), cubo, material, GRIS_APAGADO)
        obj.scale = (LADO_PIEZA, LADO_PIEZA, LADO_PIEZA)
        arranque = inicio + int(round((fin - inicio - duracion) * orden / float(PIEZAS_POR_MUNDO - 1)))
        for fotograma in [0] + list(range(arranque, arranque + duracion + 1)) + [T.FOTOGRAMA_FINAL]:
            t = T.suavizar((fotograma - arranque) / float(duracion))
            obj.location = T.mezclar(disperso, asentado, t)
            obj.rotation_euler = (0.0, 0.0, giro_inicial + (giro_final - giro_inicial) * t)
            clave(obj, "location", fotograma)
            clave(obj, "rotation_euler", fotograma)
        animar_gris(obj, LUZ[nombre])


def construir_relevo(escena, cubo, material):
    for i in range(T.RELEVO_PIEZAS):
        obj = objeto(escena, "RELEVO_%d" % i, cubo, material, GRIS_PROTAGONISTA)
        obj.scale = (LADO_RELEVO, LADO_RELEVO, LADO_RELEVO)
        for fotograma in [0] + list(range(T.RELEVO_INICIO, T.RELEVO_FIN + 1)) + [T.FOTOGRAMA_FINAL]:
            obj.location = T.posicion_relevo(i, fotograma)
            clave(obj, "location", fotograma)
        animar_gris(obj, LUZ["RELEVO"])


# ------------------------------------------------------------------ cámaras

def construir_camara(escena, formato):
    suf = T.SUFIJO[formato]
    datos = bpy.data.cameras.new("CAMDATA_%s" % suf)
    datos.type = "PERSP"
    datos.clip_start = 0.1
    datos.clip_end = 300.0
    if formato == "16x9":
        datos.sensor_fit = "HORIZONTAL"
        datos.sensor_width = T.LADO_LARGO_MM
    else:
        datos.sensor_fit = "VERTICAL"
        datos.sensor_height = T.LADO_LARGO_MM
    camara = objeto(escena, "CAM_recorrido_%s" % suf, datos)
    camara.rotation_mode = "QUATERNION"

    mira = objeto(escena, "MIRA_%s" % suf, None)
    mira.empty_display_type = "SPHERE"
    mira.empty_display_size = 0.15
    lente = objeto(escena, "LENTE_%s" % suf, None)
    lente.empty_display_type = "PLAIN_AXES"
    lente.empty_display_size = 0.1

    previo = None
    for fotograma in range(T.FOTOGRAMA_FINAL + 1):
        q = T.orientacion(formato, fotograma)
        if previo is not None and sum(a * b for a, b in zip(q, previo)) < 0.0:
            q = tuple(-a for a in q)  # mismo hemisferio: sin saltos de signo
        previo = q
        camara.location = T.posicion(fotograma)
        camara.rotation_quaternion = q
        clave(camara, "location", fotograma)
        clave(camara, "rotation_quaternion", fotograma)
        datos.lens = T.focal(formato, fotograma)
        clave(datos, "lens", fotograma)
        mira.location = T.mira(formato, fotograma)
        clave(mira, "location", fotograma)
        # Campo vertical en radianes en el eje X: glTF básico no anima el campo de la cámara.
        lente.location = (math.radians(T.campo_vertical(formato, fotograma)), 0.0, 0.0)
        clave(lente, "location", fotograma)
    return camara


def construir_anclas(escena):
    for numero, (_plano, fotograma) in enumerate(T.ANCLAS, start=1):
        nombre = "ANCLA_P%02d" % numero
        ancla = objeto(escena, nombre, None)
        ancla.empty_display_type = "PLAIN_AXES"
        ancla.empty_display_size = 0.4
        ancla.location = T.posicion(fotograma)
        escena.timeline_markers.new(nombre, frame=fotograma)
    for plano, fotograma in T.APOYOS["9x16"]:
        escena.timeline_markers.new("APOYO_%s" % plano.replace("L0-", ""), frame=fotograma)


def activar_formato(escena, formato):
    ancho, alto = T.RESOLUCION[formato]
    escena.render.resolution_x = ancho
    escena.render.resolution_y = alto
    escena.render.resolution_percentage = 100
    escena.camera = bpy.data.objects["CAM_recorrido_%s" % T.SUFIJO[formato]]


# ---------------------------------------------------------------- principal

def principal():
    opciones = argumentos()
    azar = random.Random(SEMILLA)
    escena = escena_vacia()

    cubo = malla_cubo()
    material = material_gris()
    luces_y_fondo(escena)

    objeto(escena, "SUELO", malla_suelo(60.0), material, GRIS_SUELO)

    nucleo = objeto(escena, "NUCLEO", malla_rombo(0.4, 0.5), material, GRIS_PROTAGONISTA)
    nucleo.location = T.NUCLEO
    animar_gris(nucleo, LUZ["NUCLEO"])

    for nombre in ("A", "B", "C"):
        construir_mundo(escena, nombre, cubo, material)
        construir_piezas(escena, nombre, cubo, material, azar)
    construir_relevo(escena, cubo, material)

    for formato in ("16x9", "9x16"):
        construir_camara(escena, formato)
    construir_anclas(escena)
    activar_formato(escena, opciones.formato)
    escena.frame_set(0)

    bpy.ops.wm.save_as_mainfile(filepath=SALIDA, check_existing=False)
    if not os.path.isfile(SALIDA):
        raise RuntimeError("no se escribió %s" % SALIDA)
    print("BLOCKOUT LISTO: %s (%d objetos, formato activo %s, Blender %s)"
          % (SALIDA, len(bpy.data.objects), opciones.formato, bpy.app.version_string))


principal()
