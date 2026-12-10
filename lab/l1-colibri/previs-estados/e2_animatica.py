"""ES-0022 · Animática y hojas de fotogramas clave de los tres estados.

    blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e2_animatica.py -- --formato 16x9 [--solo-claves]

Abre /work/out/estados.blend (lo deja e1_construir.py). Escribe en /work/out/:
  claves/hoja-E1-16x9.png ...  una hoja por estado: inicio, decisivo y final (lado mayor <= 640 px)
  fotogramas/16x9/f0000.png ... (640x360) o fotogramas/9x16/ (360x640), Workbench
  estados-16x9.mp4 o estados-9x16.mp4, 24 fps, montado desde esos fotogramas

Una ejecución por formato. El render es reanudable: si se acerca al límite de tiempo de la jaula, sale con
«FALTAN n» y código 0; se repite el mismo comando hasta leer «ANIMÁTICA». --limpiar borra los fotogramas
anteriores (obligatorio si cambió la escena).
"""
import argparse
import glob
import json
import os
import sys
import time

import bpy
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estados_comun as C  # noqa: E402

T0 = time.time()
SALIDA = "/work/out"
CLAVES_DIR = os.path.join(SALIDA, "claves")
CELDA = {"16x9": (360, 202), "9x16": (212, 377)}      # tamaño de cada fotograma dentro de la hoja
SEP = 2
PRESUPUESTO_S = 470                                    # deja margen bajo --tiempo 600


def argumentos():
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser(prog="e2_animatica.py")
    a.add_argument("--formato", choices=sorted(C.FORMATOS), default="16x9")
    a.add_argument("--solo-claves", action="store_true")
    a.add_argument("--sin-claves", action="store_true")
    a.add_argument("--limpiar", action="store_true")
    return a.parse_args(resto)


def fijar(bloque, propiedad, valor):
    try:
        setattr(bloque, propiedad, valor)
        return True
    except Exception as error:
        print("aviso: %s = %r no admitido (%s)" % (propiedad, valor, error))
        return False


def preparar(esc, formato):
    esc.render.engine = "BLENDER_WORKBENCH"
    s = esc.display.shading
    fijar(s, "light", "STUDIO")
    fijar(s, "color_type", "OBJECT")
    fijar(s, "background_type", "WORLD")
    fijar(s, "show_shadows", False)
    fijar(s, "show_cavity", False)
    fijar(s, "show_object_outline", False)
    fijar(s, "show_specular_highlight", True)
    fijar(esc.display, "render_aa", "5")
    fijar(esc.view_settings, "view_transform", "Standard")
    esc.camera = bpy.data.objects["CAM_estados_" + C.FORMATOS[formato]["sufijo"]]
    esc.render.resolution_percentage = 100
    fijar(esc.render, "use_file_extension", True)
    fijar(esc.render, "film_transparent", False)


def salida_imagen(esc):
    aj = esc.render.image_settings
    if hasattr(aj, "media_type"):
        fijar(aj, "media_type", "IMAGE")
    aj.file_format = "PNG"
    fijar(aj, "color_mode", "RGB")
    fijar(aj, "compression", 50)


def salida_video(esc):
    aj = esc.render.image_settings
    if hasattr(aj, "media_type"):
        fijar(aj, "media_type", "VIDEO")
    aj.file_format = "FFMPEG"
    fijar(aj, "color_mode", "RGB")
    ff = esc.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    fijar(ff, "constant_rate_factor", "HIGH")
    fijar(ff, "ffmpeg_preset", "GOOD")
    fijar(ff, "gopsize", 12)
    fijar(ff, "audio_codec", "NONE")


def pixeles(ruta):
    img = bpy.data.images.load(ruta)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)


def guardar(a, ruta):
    h, w = a.shape[:2]
    img = bpy.data.images.new("hoja", w, h, alpha=False)
    img.pixels.foreach_set(a.astype(np.float32).ravel())
    img.file_format = "PNG"
    img.filepath_raw = ruta
    img.save()
    bpy.data.images.remove(img)


def hojas(esc, formato):
    salida_imagen(esc)
    w, h = CELDA[formato]
    esc.render.resolution_x, esc.render.resolution_y = w, h
    for e in C.ESTADOS:
        celdas = []
        for est, momento, f in C.CLAVES:
            if est != e["id"]:
                continue
            ruta = os.path.join(CLAVES_DIR, "_%s-%s-%s.png" % (est, momento, formato))
            esc.frame_set(f)
            esc.render.filepath = ruta
            bpy.ops.render.render(write_still=True)
            celdas.append(pixeles(ruta))
            os.remove(ruta)
        if formato == "16x9":      # apiladas; la imagen de Blender va de abajo arriba
            hoja = np.ones((3 * h + 2 * SEP, w, 4), np.float32)
            for i, c in enumerate(reversed(celdas)):
                hoja[i * (h + SEP):i * (h + SEP) + h] = c
        else:                      # en fila
            hoja = np.ones((h, 3 * w + 2 * SEP, 4), np.float32)
            for i, c in enumerate(celdas):
                hoja[:, i * (w + SEP):i * (w + SEP) + w] = c
        destino = os.path.join(CLAVES_DIR, "hoja-%s-%s.png" % (e["id"], formato))
        guardar(hoja, destino)
        print("HOJA: %s" % destino)


def fotogramas(esc, formato, carpeta):
    """Renderiza los que falten. Devuelve cuántos quedan pendientes."""
    salida_imagen(esc)
    esc.render.resolution_x, esc.render.resolution_y = C.FORMATOS[formato]["video"]
    pendientes = [f for f in range(C.F_FIN + 1) if not os.path.isfile(os.path.join(carpeta, "f%04d.png" % f))]
    hechos = 0
    for f in pendientes:
        if time.time() - T0 > PRESUPUESTO_S:
            break
        esc.frame_set(f)
        esc.render.filepath = os.path.join(carpeta, "f%04d.png" % f)
        bpy.ops.render.render(write_still=True)
        hechos += 1
    return len(pendientes) - hechos


def montar(esc, formato, carpeta):
    destino = os.path.join(SALIDA, "estados-%s.mp4" % formato)
    for viejo in glob.glob(destino[:-4] + "*.mp4"):
        os.remove(viejo)
    se = esc.sequence_editor_create()
    tiras = se.strips if hasattr(se, "strips") else se.sequences
    tira = tiras.new_image("fotogramas", os.path.join(carpeta, "f0000.png"), 1, 0)
    for f in range(1, C.F_FIN + 1):
        tira.elements.append("f%04d.png" % f)
    salida_video(esc)
    fijar(esc.render, "use_sequencer", True)
    esc.frame_start, esc.frame_end = 0, C.F_FIN
    esc.render.fps, esc.render.fps_base = C.FPS, 1.0
    esc.render.filepath = destino
    bpy.ops.render.render(animation=True)
    if not os.path.isfile(destino):
        candidatos = sorted(glob.glob(destino[:-4] + "*.mp4"))
        if candidatos:
            os.replace(candidatos[0], destino)
    if not (os.path.isfile(destino) and os.path.getsize(destino) > 0):
        raise RuntimeError("no se generó %s" % destino)
    print("ANIMÁTICA: %s (%d bytes, %d fotogramas a %d fps)" % (destino, os.path.getsize(destino), C.F_FIN + 1, C.FPS))
    anotar_animaticas()


def anotar_animaticas():
    """Vuelca a animaticas-estados.json el tamaño de cada mp4 que haya en /work/out (leído del disco)."""
    datos = dict(id="ES-0022", fps=C.FPS, fotogramas=C.F_FIN + 1, duracion_s=C.F_FIN / C.FPS,
                 nota="bytes leídos del archivo al terminar el montaje de cualquiera de los dos formatos; "
                      "si la escena cambia hay que volver a montar los dos", animaticas={})
    for fm, d in C.FORMATOS.items():
        ruta = os.path.join(SALIDA, "estados-%s.mp4" % fm)
        if os.path.isfile(ruta):
            datos["animaticas"][fm] = dict(archivo=os.path.basename(ruta), bytes=os.path.getsize(ruta),
                                           resolucion=list(d["video"]))
    with open(os.path.join(SALIDA, "animaticas-estados.json"), "w", encoding="utf-8") as fh:
        json.dump(datos, fh, ensure_ascii=False, indent=1)


def principal():
    op = argumentos()
    bpy.ops.wm.open_mainfile(filepath=os.path.join(SALIDA, "estados.blend"))
    os.makedirs(CLAVES_DIR, exist_ok=True)
    carpeta = os.path.join(SALIDA, "fotogramas", op.formato)
    os.makedirs(carpeta, exist_ok=True)
    if op.limpiar:
        for viejo in glob.glob(os.path.join(carpeta, "f*.png")):
            os.remove(viejo)
    esc = bpy.context.scene
    preparar(esc, op.formato)
    if not op.sin_claves:
        hojas(esc, op.formato)
    if op.solo_claves:
        print("LISTO e2: hojas %s" % op.formato)
        return
    faltan = fotogramas(esc, op.formato, carpeta)
    if faltan:
        print("FALTAN %d fotogramas de %s: repita el mismo comando sin --limpiar" % (faltan, op.formato))
        return
    montar(esc, op.formato, carpeta)


principal()
