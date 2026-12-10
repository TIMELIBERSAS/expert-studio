"""ES-0022 · Qué no alcanza la rotación rígida: mide choques entre piezas y renderiza la prueba.

    blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e5_necesidades.py

Abre /work/out/estados.blend. Escribe en /work/out/:
  necesidades-estados.json   pares de caras que se cruzan entre piezas, por fotograma (reposo = fotograma 0)
  claves/necesidades.png     cuatro primeros planos (640 x 482):
      arriba izq.  cuello en reposo (f 84), como comparación
      arriba der.  el mismo encuadre al cabecear (f 160): escalón del hueso de cabeza
      abajo izq.   raíz de las alas desde arriba, en el fotograma en que más se cruzan entre sí
      abajo der.   alas tendidas vistas de frente: se ven de canto
"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estados_comun as C  # noqa: E402

SALIDA = "/work/out"
PIEZAS = ("cuerpo", "ventosas", "cola", "ala_izq", "ala_der")
PARES = (("cuerpo", "cola"), ("ventosas", "cola"), ("cuerpo", "ala_izq"), ("cuerpo", "ala_der"),
         ("ala_izq", "ala_der"), ("cola", "ala_izq"), ("cola", "ala_der"))
CELDA = (319, 240)


def arbol(ob, dg):
    ev = ob.evaluated_get(dg)
    bm = bmesh.new()
    bm.from_mesh(ev.data)
    bm.transform(ev.matrix_world)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def medir(esc):
    obs = {n: bpy.data.objects["colibri_" + n] for n in PIEZAS}
    tabla = {"%s-%s" % p: [] for p in PARES}
    for f in range(C.F_FIN + 1):
        esc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        arboles = {n: arbol(o, dg) for n, o in obs.items()}
        for a, b in PARES:
            tabla["%s-%s" % (a, b)].append(len(arboles[a].overlap(arboles[b])))
    return tabla


def mirar(cam, raiz, local_pos, local_obj):
    M = raiz.matrix_world
    p, o = M @ Vector(local_pos), M @ Vector(local_obj)
    cam.location = p
    cam.rotation_euler = (o - p).to_track_quat("-Z", "Y").to_euler()


def principal():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(SALIDA, "estados.blend"))
    esc = bpy.context.scene
    tabla = medir(esc)
    resumen = {}
    for par, v in tabla.items():
        resumen[par] = dict(reposo=v[0], maximo=max(v), fotograma_maximo=int(np.argmax(v)),
                            fotogramas_sobre_reposo=int(sum(x > v[0] for x in v)))
        print("CRUCES %s reposo %d máximo %d (f %d), %d fotogramas por encima del reposo"
              % (par, v[0], max(v), int(np.argmax(v)), resumen[par]["fotogramas_sobre_reposo"]))
    abre = [C.alas(f)["abre"] for f in range(C.F_FIN + 1)]
    f_tendida = max(range(204, C.F_FIN + 1), key=lambda f: abre[f])
    paneles = [
        dict(nombre="cuello-reposo", fotograma=84, pos=(0.55, -1.0, 0.22), obj=(0.2, 0, 0.06)),
        dict(nombre="cuello-cabeceo", fotograma=160, pos=(0.55, -1.0, 0.22), obj=(0.2, 0, 0.06)),
        dict(nombre="raiz-alas", fotograma=int(np.argmax(tabla["ala_izq-ala_der"])), pos=(-0.45, -0.45, 0.95), obj=(0.03, 0, 0.0)),
        dict(nombre="alas-tendidas", fotograma=f_tendida, pos=(1.7, -1.1, 0.75), obj=(-0.05, 0, 0.02)),
    ]
    with open(os.path.join(SALIDA, "necesidades-estados.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(id="ES-0022", unidad="pares de caras que se cruzan (BVH), malla heroe deformada",
                       resumen=resumen, paneles=paneles, por_fotograma=tabla), fh, ensure_ascii=False, indent=1)

    esc.render.engine = "BLENDER_WORKBENCH"
    s = esc.display.shading
    s.light, s.color_type, s.background_type = "STUDIO", "OBJECT", "WORLD"
    s.show_shadows, s.show_object_outline = False, False
    s.show_cavity = True
    esc.display.render_aa = "8"
    esc.view_settings.view_transform = "Standard"
    esc.world.color = (0.16, 0.16, 0.17)
    for o in bpy.data.objects:
        if o.name.startswith("colibri_") and o.type == "MESH":
            o.color = (0.30, 0.45, 0.95, 1)
        elif o.type == "MESH":
            o.hide_render = True
    aj = esc.render.image_settings
    if hasattr(aj, "media_type"):
        aj.media_type = "IMAGE"
    aj.file_format, aj.color_mode = "PNG", "RGB"
    dat = bpy.data.cameras.new("detalle")
    dat.lens, dat.clip_start = 50, 0.02
    cam = bpy.data.objects.new("detalle", dat)
    esc.collection.objects.link(cam)
    esc.camera = cam
    esc.render.resolution_x, esc.render.resolution_y = CELDA
    raiz = bpy.data.objects["colibri_raiz"]
    celdas = []
    for p in paneles:
        esc.frame_set(p["fotograma"])
        bpy.context.view_layer.update()
        mirar(cam, raiz, p["pos"], p["obj"])
        ruta = os.path.join(SALIDA, "claves", "_nec_%s.png" % p["nombre"])
        esc.render.filepath = ruta
        bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(ruta)
        a = np.empty(CELDA[0] * CELDA[1] * 4, dtype=np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        os.remove(ruta)
        celdas.append(a.reshape(CELDA[1], CELDA[0], 4))
    w, h = CELDA
    hoja = np.ones((2 * h + 2, 2 * w + 2, 4), np.float32)
    hoja[h + 2:, :w], hoja[h + 2:, w + 2:] = celdas[0], celdas[1]      # fila de arriba (la imagen va de abajo arriba)
    hoja[:h, :w], hoja[:h, w + 2:] = celdas[2], celdas[3]
    img = bpy.data.images.new("necesidades", hoja.shape[1], hoja.shape[0], alpha=False)
    img.pixels.foreach_set(hoja.ravel())
    img.file_format = "PNG"
    img.filepath_raw = os.path.join(SALIDA, "claves", "necesidades.png")
    img.save()
    print("NECESIDADES: %s; paneles en fotogramas %s" % (img.filepath_raw, [p["fotograma"] for p in paneles]))


principal()
