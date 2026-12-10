"""ES-0022 · Lámina de trayectoria: planta y alzado con el recorrido del colibrí y de las dos cámaras.

    blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e3_lamina.py

No necesita estados.blend: dibuja desde estados_comun.py. Escribe /work/out/claves/trayectoria.png (640 x 632).
Planta: el colibrí sale hacia arriba (+X) y vira a su izquierda (+Y, a la izquierda de la lámina); la horizontal
es -Y. Alzado: misma horizontal. En gris, el mundo 1, los umbrales e hitos del trayecto y el mundo 2.
"""
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estados_comun as C  # noqa: E402

SALIDA = "/work/out/claves"
ANCHO, ALTO_PLANTA, ALTO_ALZADO, SEP = 640, 470, 160, 2
ESCALA = 30.0                                  # unidades de escena a lo ancho de la lámina
CENTRO_PLANTA = (6.6, 7.5)                 # (x, y) de escena en el centro de la planta
FONDO = (0.93, 0.93, 0.92)
AZUL = (0.10, 0.24, 0.85, 1)
TINTA = (0.12, 0.12, 0.13, 1)
OCRE = (0.82, 0.42, 0.08, 1)
GRIS = (0.62, 0.62, 0.63, 1)
HITOS = [0, 84, 120, 157, 204, 276, 336, 384]
# Orientación del texto: columnas = derecha, arriba y normal del rótulo.
M_PLANTA = Matrix(((0, 1, 0), (-1, 0, 0), (0, 0, 1)))
M_ALZADO = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0)))


def enlazar(ob, color, grupo):
    bpy.context.scene.collection.objects.link(ob)
    ob.color = color
    grupo.append(ob)
    return ob


def tubo(nombre, puntos, radio, color, grupo):
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = radio, 2
    sp = cu.splines.new("POLY")
    sp.points.add(len(puntos) - 1)
    for p, q in zip(sp.points, puntos):
        p.co = (q[0], q[1], q[2], 1.0)
    return enlazar(bpy.data.objects.new(nombre, cu), color, grupo)


def bola(nombre, p, radio, color, grupo, cubo=False):
    if cubo:
        bpy.ops.mesh.primitive_cube_add(size=radio * 2, location=p)
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=radio, location=p, segments=16, ring_count=8)
    ob = bpy.context.active_object
    ob.name = nombre
    ob.color = color
    grupo.append(ob)
    return ob


def rotulo(texto, p, M, color, grupo, tam=0.62):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body = texto
    cu.size = tam
    ob = bpy.data.objects.new("txt_" + texto, cu)
    ob.matrix_world = Matrix.Translation(Vector(p)) @ M.to_4x4()
    return enlazar(ob, color, grupo)


def camara_orto(nombre, pos, M, escala):
    dat = bpy.data.cameras.new(nombre)
    dat.type = "ORTHO"
    dat.ortho_scale = escala
    dat.clip_start, dat.clip_end = 0.1, 500
    ob = bpy.data.objects.new(nombre, dat)
    ob.matrix_world = Matrix.Translation(Vector(pos)) @ M.to_4x4()
    bpy.context.scene.collection.objects.link(ob)
    return ob


def render(esc, cam, w, h, ruta):
    esc.camera = cam
    esc.render.resolution_x, esc.render.resolution_y = w, h
    esc.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(ruta)
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    os.remove(ruta)
    return a.reshape(h, w, 4)


def principal():
    os.makedirs(SALIDA, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    esc = bpy.context.scene
    esc.render.engine = "BLENDER_WORKBENCH"
    s = esc.display.shading
    s.light, s.color_type, s.background_type = "FLAT", "OBJECT", "WORLD"
    s.show_shadows = s.show_cavity = s.show_object_outline = False
    esc.display.render_aa = "8"
    esc.view_settings.view_transform = "Standard"
    mundo = bpy.data.worlds.new("papel")
    mundo.color = FONDO
    esc.world = mundo
    aj = esc.render.image_settings
    if hasattr(aj, "media_type"):
        aj.media_type = "IMAGE"
    aj.file_format, aj.color_mode = "PNG", "RGB"

    comun, solo_planta, solo_alzado = [], [], []
    fs = range(C.F_FIN + 1)
    tubo("recorrido_colibri", [C.colibri(f)["pos"] for f in fs], 0.07, AZUL, comun)
    tubo("recorrido_cam_H", [C.camara("16x9", f)["pos"] for f in fs], 0.05, TINTA, comun)
    tubo("recorrido_cam_V", [C.camara("9x16", f)["pos"] for f in fs], 0.05, OCRE, comun)
    for nombre, centro, medidas, giro, forma in C.mundos():
        if forma == "cilindro":
            bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.5, depth=1.0)
        else:
            bpy.ops.mesh.primitive_cube_add(size=1.0)
        ob = bpy.context.active_object
        ob.location, ob.scale, ob.rotation_euler = centro, medidas, (0, 0, giro)
        ob.color = GRIS
        comun.append(ob)
    for f in HITOS:
        b = C.colibri(f)["pos"]
        bola("hito_%d" % f, b, 0.20, AZUL, comun)
        for fm, color in (("16x9", TINTA), ("9x16", OCRE)):
            k = C.camara(fm, f)
            bola("cam_%s_%d" % (fm, f), k["pos"], 0.16, color, comun, cubo=True)
            tubo("mira_%s_%d" % (fm, f), [k["pos"], b], 0.012, color, comun)

    # Rótulos de la planta (z alto para que queden encima) y del alzado (x muy negativo, delante de todo).
    def en_planta(texto, x, y, color=TINTA, tam=0.62):
        rotulo(texto, (x, y, 9.0), M_PLANTA, color, solo_planta, tam)

    def en_alzado(texto, y, z, color=TINTA, tam=0.62):
        rotulo(texto, (-30.0, y, z), M_ALZADO, color, solo_alzado, tam)

    en_planta("PLANTA", -2.2, 4.4, TINTA, 0.8)
    en_planta("colibri", -3.2, 4.4, AZUL)
    en_planta("camara 16:9", -3.2, 0.6, TINTA)
    en_planta("camara 9:16", -3.2, -3.2, OCRE)
    en_planta("cubo = camara en cada hito; linea fina = mira al colibri", 15.6, 22.0, TINTA, 0.48)
    en_planta("gris = mundo 1, umbrales e hitos del trayecto, mundo 2", 14.8, 22.0, TINTA, 0.48)
    en_planta("mundo 1", -1.1, 2.6, TINTA, 0.55)
    m2 = [c for n, c, *_ in C.mundos() if n == "MUNDO2_base"][0]
    en_planta("mundo 2", m2[0] + 2.4, m2[1] + 1.6, TINTA, 0.55)
    for f, texto in ((204, "E3 f204"), (276, "f276"), (336, "f336"), (384, "f384 fin")):
        k = C.camara("16x9", f)["pos"]
        en_planta(texto, k[0] - 0.2, k[1] - 0.5, TINTA, 0.5)
    en_alzado("ALZADO (misma horizontal)", 22.0, 6.3, TINTA, 0.8)
    en_alzado("suelo", 22.0, 0.15, TINTA, 0.5)
    suelo = tubo("suelo", [(0, 22.5, 0), (0, -7.5, 0)], 0.02, TINTA, solo_alzado)
    suelo.location = (-29.0, 0, 0)

    cam_p = camara_orto("planta", (CENTRO_PLANTA[0], CENTRO_PLANTA[1], 60.0), M_PLANTA, ESCALA)
    cam_a = camara_orto("alzado", (-60.0, CENTRO_PLANTA[1], 3.4), M_ALZADO, ESCALA)
    for o in solo_alzado:
        o.hide_render = True
    planta = render(esc, cam_p, ANCHO, ALTO_PLANTA, os.path.join(SALIDA, "_planta.png"))
    for o in solo_alzado:
        o.hide_render = False
    for o in solo_planta:
        o.hide_render = True
    alzado = render(esc, cam_a, ANCHO, ALTO_ALZADO, os.path.join(SALIDA, "_alzado.png"))

    hoja = np.zeros((ALTO_PLANTA + SEP + ALTO_ALZADO, ANCHO, 4), np.float32)
    hoja[..., 3] = 1.0
    hoja[:ALTO_ALZADO] = alzado                    # la imagen va de abajo arriba: el alzado queda debajo
    hoja[ALTO_ALZADO + SEP:] = planta
    img = bpy.data.images.new("trayectoria", ANCHO, hoja.shape[0], alpha=False)
    img.pixels.foreach_set(hoja.ravel())
    img.file_format = "PNG"
    img.filepath_raw = os.path.join(SALIDA, "trayectoria.png")
    img.save()
    print("LÁMINA: %s" % img.filepath_raw)


principal()
