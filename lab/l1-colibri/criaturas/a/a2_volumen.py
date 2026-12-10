"""ES-0032 · a2 · volumen y anatomía en arcilla: cuatro vistas de la escultura con plumaje.

Uso: ... -P /work/criaturas/a/a2_volumen.py -- 1|2 [estado]
Vistas: lateral, tres cuartos frontal, tres cuartos trasera alta, frontal desde abajo.
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

arg = sys.argv[sys.argv.index("--") + 1:]
C = int(arg[0])
estado = arg[1] if len(arg) > 1 else ("reposo" if C == 1 else "despegue")
p = ca.pose(ca.BASE[C](), estado)

F, centro = (1.02, (0.03, 0, 0.08)) if C == 1 else (1.75, (-0.22, 0, -0.30))
if len(arg) > 2:
    F = float(arg[2])
    centro = (float(arg[3]), 0, float(arg[4]))
d = F * 85 / 36
vistas = [("lateral", 0, 0), ("tres cuartos frontal", -42, 8), ("tres cuartos trasera alta", 138, 28),
          ("frontal desde abajo", -82, -24)]
sc = cc.limpiar(res=(320, 320), muestras=32)
cc.mundo((0.02, 0.022, 0.026), 1.0)
cc.luz_experiencia(centro, k=1.3, principal=42, borde=110, relleno=7)
raiz, cuenta = cc.construir(p, cc.mats_arcilla(), "ave")
print("CUENTA", cuenta)
rutas = []
for i, (nom, rz, el) in enumerate(vistas):
    raiz.rotation_euler = (0, 0, math.radians(rz))
    for o in [o for o in sc.objects if o.type in ("CAMERA", "FONT")]:
        bpy.data.objects.remove(o)
    e = math.radians(el)
    cam = cc.camara((centro[0], centro[1] - d * math.cos(e), centro[2] + d * math.sin(e)), centro, lente=85)
    cc.rotulo(cam, f"C{C} · {nom}")
    rutas.append(cc.render(f"{cc.TMP}/c{C}-vol-{i}.png"))
cc.hoja(rutas, 2, f"{cc.SAL}/c{C}-volumen.png")
