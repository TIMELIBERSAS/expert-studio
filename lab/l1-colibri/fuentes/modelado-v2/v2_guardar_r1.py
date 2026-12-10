# ES-0019 r2 · Conserva la entrega de la ronda 1 con sufijo -r1 antes de regenerar (no sobrescribe si ya existe).
# Uso: blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_guardar_r1.py
import os
import shutil

OUT = "/work/v2/out"
PARES = [("glb/colibri_v2_heroe.glb", "glb/colibri_v2_heroe-r1.glb"), ("glb/colibri_v2_movil.glb", "glb/colibri_v2_movil-r1.glb"),
         ("glb/colibri_v2_lejano.glb", "glb/colibri_v2_lejano-r1.glb"),
         ("glb/colibri_v2_heroe_cristal.glb", "glb/colibri_v2_heroe_cristal-r1.glb"),
         ("colibri_v2.blend", "colibri_v2-r1.blend"), ("medidas.json", "medidas-r1.json")]
for a, b in PARES:
    a, b = os.path.join(OUT, a), os.path.join(OUT, b)
    if os.path.exists(b):
        print("YA EXISTE", b, os.path.getsize(b))
    else:
        shutil.copy2(a, b)
        print("COPIADO", b, os.path.getsize(b))
