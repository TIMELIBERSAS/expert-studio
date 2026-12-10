"""Exporta las cámaras del blockout: camaras.glb y camaras.json.

    blender -b --factory-startup --offline-mode --python-exit-code 1 \
        -P /work/previs/exportar.py

Abre blockout.blend (junto a este script) y escribe, en la misma carpeta:

  camaras.glb   cámaras, puntos de mira, vacíos de lente y anclas, con su
                animación muestreada fotograma a fotograma. Sin mallas ni materiales.
  camaras.json  lo que Blender evalúa en cada fotograma (posición, cuaternión,
                focal y campo de visión vertical), para verificar.py.

El campo de visión del JSON no sale de la fórmula: se mide en el encuadre
que Blender calcula para la cámara (view_frame), con la resolución del formato.
"""

import json
import math
import os
import sys

import bpy

AQUI = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "/work/previs"
sys.path.insert(0, AQUI)

import trayectoria as T  # noqa: E402

ENTRADA = os.path.join(AQUI, "blockout.blend")
SALIDA_GLB = os.path.join(AQUI, "camaras.glb")
SALIDA_JSON = os.path.join(AQUI, "camaras.json")

PREFIJOS = ("CAM_recorrido_", "MIRA_", "LENTE_", "ANCLA_")


def campo_vertical_medido(camara_evaluada, escena):
    """Campo vertical en grados según el encuadre que calcula Blender."""
    esquinas = camara_evaluada.data.view_frame(scene=escena)
    ys = [e.y for e in esquinas]
    fondo = abs(esquinas[0].z)
    return math.degrees(2.0 * math.atan((max(ys) - min(ys)) / (2.0 * fondo)))


def muestrear(escena, formato):
    ancho, alto = T.RESOLUCION[formato]
    escena.render.resolution_x = ancho
    escena.render.resolution_y = alto
    escena.render.resolution_percentage = 100
    nombre = "CAM_recorrido_%s" % T.SUFIJO[formato]
    camara = bpy.data.objects[nombre]
    escena.camera = camara

    cuadros = []
    for fotograma in range(T.FOTOGRAMA_FINAL + 1):
        escena.frame_set(fotograma)
        grafo = bpy.context.evaluated_depsgraph_get()
        evaluada = camara.evaluated_get(grafo)
        posicion, giro, _escala = evaluada.matrix_world.decompose()
        cuadros.append({
            "f": fotograma,
            "p": [posicion.x, posicion.y, posicion.z],
            "q": [giro.w, giro.x, giro.y, giro.z],
            "focal": evaluada.data.lens,
            "campo": campo_vertical_medido(evaluada, escena),
        })

    def como_ancla(plano, fotograma):
        c = cuadros[fotograma]
        return {
            "plano": plano,
            "fotograma": fotograma,
            "segundo": fotograma / float(T.FPS),
            "posicion": c["p"],
            "cuaternion": c["q"],
            "focal_mm": c["focal"],
            "campo_vertical_grados": c["campo"],
        }

    return {
        "camara": nombre,
        "resolucion": [ancho, alto],
        "anclas": [como_ancla(p, f) for p, f in T.ANCLAS],
        "apoyos": [como_ancla(p, f) for p, f in T.APOYOS[formato]],
        "fotogramas": cuadros,
    }


def exportar_glb(escena):
    try:
        import addon_utils
        addon_utils.enable("io_scene_gltf2", default_set=False)
    except Exception as error:
        print("aviso: no se pudo activar el exportador glTF incluido (%s)" % error)
    if not hasattr(bpy.ops.export_scene, "gltf"):
        raise RuntimeError("este Blender no trae el exportador glTF")

    for obj in escena.objects:
        obj.select_set(obj.name.startswith(PREFIJOS))
    bpy.context.view_layer.objects.active = bpy.data.objects["CAM_recorrido_H"]

    deseados = {
        "filepath": SALIDA_GLB,
        "export_format": "GLB",
        "use_selection": True,
        "export_cameras": True,
        "export_lights": False,
        "export_extras": False,
        "export_yup": True,
        "export_apply": False,
        "export_materials": "NONE",
        "export_animations": True,
        "export_animation_mode": "SCENE",
        "export_frame_range": True,
        "export_frame_step": 1,
        "export_force_sampling": True,
        "export_optimize_animation_size": False,
        "export_optimize_animation_keep_anim_object": True,
        "export_bake_animation": False,
    }
    admitidos = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys())
    opciones = {k: v for k, v in deseados.items() if k in admitidos}
    omitidos = sorted(set(deseados) - set(opciones))
    if omitidos:
        print("aviso: opciones que este exportador no conoce y se omiten: %s" % ", ".join(omitidos))
    resultado = bpy.ops.export_scene.gltf(**opciones)
    if "FINISHED" not in resultado or not os.path.isfile(SALIDA_GLB):
        raise RuntimeError("la exportación glTF no terminó: %s" % (resultado,))


def principal():
    if not os.path.isfile(ENTRADA):
        raise RuntimeError("falta %s: ejecute antes blockout.py" % ENTRADA)
    bpy.ops.wm.open_mainfile(filepath=ENTRADA)
    escena = bpy.context.scene
    escena.frame_start = 0
    escena.frame_end = T.FOTOGRAMA_FINAL

    datos = {
        "esquema": "l0-camaras/1",
        "blender": bpy.app.version_string,
        "fps": T.FPS,
        "fotograma_final": T.FOTOGRAMA_FINAL,
        "ejes": "Blender: Z arriba, diestro, metros. Cuaternión (w, x, y, z). "
                "La cámara mira por -Z local con +Y arriba.",
        "campo": "vertical, en grados, medido en el encuadre de Blender",
        "formatos": {formato: muestrear(escena, formato) for formato in ("16x9", "9x16")},
    }
    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
        f.write("\n")

    escena.frame_set(0)
    exportar_glb(escena)
    print("EXPORTACIÓN LISTA: %s (%d bytes), %s (%d bytes)" % (
        SALIDA_GLB, os.path.getsize(SALIDA_GLB), SALIDA_JSON, os.path.getsize(SALIDA_JSON)))


principal()
