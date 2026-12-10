"""Animática del Laboratorio 0: vídeo y un fotograma fijo por plano.

    blender -b --factory-startup --offline-mode --python-exit-code 1 \
        -P /work/previs/animatica.py -- --formato 16x9 [--motor auto] [--paso 1] [--solo-planos]

Abre blockout.blend (junto a este script) y escribe, en la misma carpeta:

  animatica-16x9.mp4  (480 x 270)   o   animatica-9x16.mp4  (270 x 480)
  planos/L0-P0N-<formato>.png       un fotograma por ancla; en vertical,
                                    además los dos apoyos del plano 4

Una ejecución por formato, para no pasar del límite de tiempo.

Motor:
  auto       prueba Workbench con un fotograma; si falla, usa Cycles en CPU.
  workbench  fuerza Workbench (necesita poder dibujar sin pantalla).
  cycles     fuerza Cycles en CPU con muy pocas muestras.
Si Workbench hace caer a Blender en lugar de dar error, repita con --motor cycles.

--paso N renderiza uno de cada N fotogramas conservando la duración (más barato).
"""

import argparse
import glob
import os
import sys

import bpy

AQUI = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/work/previs"
sys.path.insert(0, AQUI)

import trayectoria as T  # noqa: E402

ENTRADA = os.path.join(AQUI, "blockout.blend")
CARPETA_PLANOS = os.path.join(AQUI, "planos")
MUESTRAS_CYCLES = 8


def argumentos():
    resto = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    analizador = argparse.ArgumentParser(prog="animatica.py")
    analizador.add_argument("--formato", choices=sorted(T.FORMATOS), default="16x9")
    analizador.add_argument("--motor", choices=("auto", "workbench", "cycles"), default="auto")
    analizador.add_argument("--paso", type=int, default=1)
    analizador.add_argument("--solo-planos", action="store_true")
    opciones = analizador.parse_args(resto)
    if opciones.paso < 1 or T.FOTOGRAMA_FINAL % opciones.paso != 0:
        analizador.error("--paso debe dividir a %d" % T.FOTOGRAMA_FINAL)
    return opciones


def fijar(bloque, propiedad, valor):
    """Asigna si la propiedad existe y admite el valor; devuelve si lo logró."""
    try:
        setattr(bloque, propiedad, valor)
        return True
    except Exception as error:
        print("aviso: %s = %r no admitido (%s)" % (propiedad, valor, error))
        return False


def usar_workbench(escena):
    escena.render.engine = "BLENDER_WORKBENCH"
    sombreado = escena.display.shading
    fijar(sombreado, "light", "STUDIO")
    fijar(sombreado, "color_type", "OBJECT")
    fijar(sombreado, "background_type", "WORLD")
    fijar(sombreado, "show_shadows", False)
    fijar(sombreado, "show_cavity", False)
    fijar(sombreado, "show_object_outline", False)
    fijar(escena.display, "render_aa", "5")


def usar_cycles(escena):
    escena.render.engine = "CYCLES"
    c = escena.cycles
    fijar(c, "device", "CPU")
    fijar(c, "samples", MUESTRAS_CYCLES)
    fijar(c, "use_adaptive_sampling", False)
    fijar(c, "use_denoising", False)
    fijar(c, "max_bounces", 2)
    fijar(c, "diffuse_bounces", 1)
    fijar(c, "glossy_bounces", 0)
    fijar(c, "transmission_bounces", 0)
    fijar(c, "volume_bounces", 0)
    fijar(c, "caustics_reflective", False)
    fijar(c, "caustics_refractive", False)
    fijar(escena.render, "use_persistent_data", True)


def salida_imagen(escena):
    ajustes = escena.render.image_settings
    if hasattr(ajustes, "media_type"):
        fijar(ajustes, "media_type", "IMAGE")
    ajustes.file_format = "PNG"
    fijar(ajustes, "color_mode", "RGB")


def salida_video(escena):
    ajustes = escena.render.image_settings
    if hasattr(ajustes, "media_type"):
        fijar(ajustes, "media_type", "VIDEO")
    ajustes.file_format = "FFMPEG"
    fijar(ajustes, "color_mode", "RGB")
    ff = escena.render.ffmpeg
    ff.format = "MPEG4"
    ff.codec = "H264"
    fijar(ff, "constant_rate_factor", "MEDIUM")
    fijar(ff, "ffmpeg_preset", "GOOD")
    fijar(ff, "gopsize", 12)
    fijar(ff, "audio_codec", "NONE")


def renderizar_fijo(escena, fotograma, ruta):
    salida_imagen(escena)
    escena.frame_set(fotograma)
    escena.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    return os.path.isfile(ruta) and os.path.getsize(ruta) > 0


def elegir_motor(escena, pedido):
    if pedido == "cycles":
        usar_cycles(escena)
        return "cycles"
    usar_workbench(escena)
    if pedido == "workbench":
        return "workbench"
    prueba = os.path.join(CARPETA_PLANOS, "_prueba_workbench.png")
    try:
        sirve = renderizar_fijo(escena, 0, prueba)
    except Exception as error:
        print("aviso: Workbench no pudo renderizar (%s)" % error)
        sirve = False
    if os.path.isfile(prueba):
        os.remove(prueba)
    if sirve:
        return "workbench"
    print("aviso: Workbench no sirve aquí; se usa Cycles en CPU con %d muestras" % MUESTRAS_CYCLES)
    usar_cycles(escena)
    return "cycles"


def principal():
    opciones = argumentos()
    formato = opciones.formato
    if not os.path.isfile(ENTRADA):
        raise RuntimeError("falta %s: ejecute antes blockout.py" % ENTRADA)
    bpy.ops.wm.open_mainfile(filepath=ENTRADA)
    os.makedirs(CARPETA_PLANOS, exist_ok=True)

    escena = bpy.context.scene
    ancho, alto = T.RESOLUCION[formato]
    escena.render.resolution_x = ancho
    escena.render.resolution_y = alto
    escena.render.resolution_percentage = 100
    escena.camera = bpy.data.objects["CAM_recorrido_%s" % T.SUFIJO[formato]]
    escena.frame_start = 0
    escena.frame_end = T.FOTOGRAMA_FINAL
    fijar(escena.render, "use_file_extension", True)
    fijar(escena.render, "film_transparent", False)

    motor = elegir_motor(escena, opciones.motor)
    print("MOTOR: %s" % motor)

    # Un fotograma fijo por plano.
    faltan = []
    for plano, fotograma in sorted(T.ANCLAS + T.APOYOS[formato], key=lambda par: par[1]):
        ruta = os.path.join(CARPETA_PLANOS, "%s-%s.png" % (plano, formato))
        if not renderizar_fijo(escena, fotograma, ruta):
            faltan.append(ruta)
        else:
            print("PLANO: %s" % ruta)

    # Vídeo.
    if not opciones.solo_planos:
        destino = os.path.join(AQUI, "animatica-%s.mp4" % formato)
        for viejo in glob.glob(os.path.join(AQUI, "animatica-%s*.mp4" % formato)):
            os.remove(viejo)
        salida_video(escena)
        escena.frame_step = opciones.paso
        escena.render.fps = T.FPS
        escena.render.fps_base = float(opciones.paso)  # conserva los 24 s
        escena.render.filepath = destino
        bpy.ops.render.render(animation=True)
        if not os.path.isfile(destino):
            # Algunas versiones añaden el rango de fotogramas al nombre.
            candidatos = sorted(glob.glob(os.path.join(AQUI, "animatica-%s*.mp4" % formato)))
            if candidatos:
                os.replace(candidatos[0], destino)
        if os.path.isfile(destino) and os.path.getsize(destino) > 0:
            print("ANIMÁTICA: %s (%d bytes)" % (destino, os.path.getsize(destino)))
        else:
            faltan.append(destino)

    if faltan:
        raise RuntimeError("no se generaron: %s" % ", ".join(faltan))
    print("ANIMÁTICA LISTA: formato %s, motor %s, paso %d" % (formato, motor, opciones.paso))


principal()
