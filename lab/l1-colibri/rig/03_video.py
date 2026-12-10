# Un mp4 corto por ciclo (640×360, 24 fps, Workbench), reproduciendo las acciones del .blend por sus pistas NLA.
# «reposo» y «avance» llevan «aleteo» encima, como hará el visor. Los mp4 no se versionan.
# Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/03_video.py -- [reposo aleteo avance]
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector

import rig_comun as C
import rig_anim as A

OUT = "/work/out/video"
os.makedirs(OUT, exist_ok=True)
pedir = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.open_mainfile(filepath="/work/out/rig.blend")
esc = bpy.context.scene
arm = bpy.data.objects["colibri_rig"]
piezas = {k: bpy.data.objects["colibri_" + k] for k in C.PIEZAS if "colibri_" + k in bpy.data.objects}
for o in piezas.values():
    o.color = (0.62, 0.62, 0.64, 1)
cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
esc.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.clip_start, cam.data.clip_end = 0.01, 50
esc.camera = cam
esc.world = esc.world or bpy.data.worlds.new("mundo")
esc.world.color = (0.93, 0.93, 0.94)
esc.view_settings.view_transform = "Standard"
esc.render.film_transparent = False
esc.render.engine = "BLENDER_WORKBENCH"
esc.display.render_aa = "8"
sh = esc.display.shading
sh.light, sh.color_type, sh.show_cavity, sh.show_shadows, sh.show_object_outline = "STUDIO", "OBJECT", True, False, False
sh.background_type = "WORLD"
esc.render.resolution_x, esc.render.resolution_y, esc.render.resolution_percentage = 640, 360, 100
esc.render.fps = C.FPS
try:
    esc.render.image_settings.media_type = "VIDEO"
except Exception as ex:
    print("AVISO media_type:", ex)
esc.render.image_settings.file_format = "FFMPEG"
esc.render.ffmpeg.format = "MPEG4"
esc.render.ffmpeg.codec = "H264"
esc.render.ffmpeg.constant_rate_factor = "MEDIUM"
esc.render.ffmpeg.audio_codec = "NONE"

pistas = {p.name: p for p in arm.animation_data.nla_tracks}
largo = {n: int(p.strips[0].action_frame_end) for n, p in pistas.items()}
VIDEOS = dict(reposo=dict(capas=("reposo", "aleteo"), fotogramas=96, az=25, el=10, escala=1.9, centro=(0, 0, 0)),
              aleteo=dict(capas=("aleteo",), fotogramas=48, az=55, el=18, escala=2.6, centro=(0.05, 0, 0.02)),
              avance=dict(capas=("avance", "aleteo"), fotogramas=96, az=20, el=8, escala=2.1, centro=(0, 0, 0)))
D = np.load("/work/out/rig_heroe.npz")
res = {}
for nombre in (pedir or VIDEOS):
    v = VIDEOS[nombre]
    for n, p in pistas.items():
        p.mute = n not in v["capas"]
        p.strips[0].repeat = max(1.0, v["fotogramas"] / largo[n])
    a, e = math.radians(v["az"]), math.radians(v["el"])
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(v["centro"]) + d * 8
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = v["escala"]
    # Comprobación: la pose que dan las pistas NLA en un fotograma coincide con la del ciclo horneado
    f = 13
    esc.frame_set(f)
    dif = 0.0
    for capa in v["capas"]:
        N = largo[capa]
        for h in arm.pose.bones:
            k = "clip/%s/%s/quat" % (capa, h.name)
            if k in D.files:
                q = D[k][f % N]
                dif = max(dif, float(min(np.abs(np.array(h.rotation_quaternion) - q).max(),
                                         np.abs(np.array(h.rotation_quaternion) + q).max())))
    esc.frame_start, esc.frame_end = 0, v["fotogramas"] - 1
    esc.render.filepath = "%s/%s.mp4" % (OUT, nombre)
    bpy.ops.render.render(animation=True)
    hechos = sorted(x for x in os.listdir(OUT) if x.startswith(nombre))
    res[nombre] = dict(capas=list(v["capas"]), fotogramas=v["fotogramas"], segundos=round(v["fotogramas"] / C.FPS, 2),
                       diferencia_nla_frente_a_horneado=round(dif, 6), archivos={x: os.path.getsize(OUT + "/" + x) for x in hechos})
    print("VIDEO", nombre, json.dumps(res[nombre]))
with open("/work/out/medidas_video.json", "w", encoding="utf-8") as fh:
    json.dump(res, fh, indent=1, ensure_ascii=False)
print("LISTO video")
