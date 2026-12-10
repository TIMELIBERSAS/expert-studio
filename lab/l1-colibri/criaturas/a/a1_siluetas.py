"""ES-0032 · a1 · nueve miniaturas de silueta en negro puro por concepto (lateral y tres cuartos).

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/criaturas/a/a1_siluetas.py -- 1|2
Las miniaturas salen de la propia escultura paramétrica sin plumaje de contorno: varían
proporción (pico, pecho, cola), postura y posición de alas, no el dibujo.
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

C = int(sys.argv[sys.argv.index("--") + 1])
p0 = ca.BASE[C]()
W = dict  # alias corto


def variantes():
    if C == 1:
        return [
            ("1 lateral · alas en V alta", ca.pose(p0, "reposo"), 0),
            ("2 lateral · batida adelante", ca.con(p0, alas=[W(e=8, b=52, p=35, arco=0.1, torsion=12)], cola_abanico=70,
                                                   cola_cabeceo=38), 0),
            ("3 lateral · despegue", ca.pose(p0, "despegue"), 0),
            ("4 lateral · pico largo, alas bajas", ca.con(p0, pico_L=0.27, quilla=0.5,
                                                          alas=[W(e=-38, b=-10, p=10, arco=-0.08, torsion=8)],
                                                          cola_abanico=36, cola_cabeceo=8), 0),
            ("5 lateral · crucero", ca.con(ca.pose(p0, "desplazamiento"),
                                           alas=[W(e=28, b=-12, p=8, arco=0.14, torsion=12)]), 0),
            ("6 tres cuartos · alas en V alta", ca.pose(p0, "reposo"), -40),
            ("7 tres cuartos · alas tendidas", ca.con(p0, alas=[W(e=6, b=-6, p=12, arco=0.12, torsion=10)],
                                                      cola_abanico=96, cola_cabeceo=26), -40),
            ("8 tres cuartos trasero · despegue", ca.pose(p0, "despegue"), 140),
            ("9 lateral · batida atrás invertida", ca.con(p0, alas=[W(e=20, b=-62, p=150, arco=0.10, torsion=-14)],
                                                          cola_abanico=44, cola_cabeceo=30), 0),
        ]
    return [
        ("1 lateral · cerrada, cola colgante", ca.pose(p0, "reposo"), 0),
        ("2 lateral · suspendida, alas altas", ca.con(p0, alas=[W(e=48, b=-18, p=16, arco=0.12, torsion=12)]), 0),
        ("3 lateral · despegue", ca.pose(p0, "despegue"), 0),
        ("4 lateral · crucero, cola en estela", ca.con(ca.pose(p0, "desplazamiento"),
                                                       alas=[W(e=30, b=-12, p=8, arco=0.14, torsion=12)]), 0),
        ("5 lateral · cola en lira abierta", ca.con(p0, alas=[W(e=-30, b=-14, p=10, arco=-0.06, torsion=8)],
                                                    cola_abanico=58, cola_lira=0.05, cola_cabeceo=24), 0),
        ("6 tres cuartos · cerrada", ca.pose(p0, "reposo"), -40),
        ("7 tres cuartos · alas tendidas, cola abierta", ca.con(p0, alas=[W(e=8, b=-6, p=12, arco=0.12, torsion=10)],
                                                                cola_abanico=52, cola_cabeceo=22), -40),
        ("8 tres cuartos trasero · despegue", ca.pose(p0, "despegue"), 140),
        ("9 lateral · rectrices cortas (control)", ca.con(p0, cola_L=[0.10, 0.13, 0.17, 0.25, 0.55],
                                                          alas=[W(e=48, b=-18, p=16, arco=0.12, torsion=12)]), 0),
    ]


celda = (1.12, 0.98) if C == 1 else (1.9, 1.7)
res = (640, int(640 * celda[1] / celda[0]))
sc = cc.limpiar(res=res, muestras=8)
sc.cycles.use_denoising = False
sc.view_settings.view_transform = "Standard"
cc.mundo((1, 1, 1), 1.0)
negro = cc.mats_uniforme(cc.mat_plano("negro", (0, 0, 0)))
cam = cc.camara((0, -20, 0), (0, 0, 0), orto=3 * celda[0])
gris = cc.mat_plano("gris", (0.35, 0.35, 0.35))
for i, (rot, p, rz) in enumerate(variantes()):
    col, fil = i % 3, i // 3
    x, z = (col - 1) * celda[0], (1 - fil) * celda[1]
    dx = 0.0 if C == 1 else 0.35
    cc.construir(p, negro, f"v{i}", loc=(x + dx, 0, z + (0.0 if C == 1 else 0.25)), rotz=math.radians(rz),
                 contorno=False)
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = rot
    cu.size = 0.041 * celda[0]
    cu.materials.append(gris)
    ob = bpy.data.objects.new("t", cu)
    ob.location = (x - celda[0] * 0.47, -5, z - celda[1] * 0.46)
    ob.rotation_euler = (math.radians(90), 0, 0)
    sc.collection.objects.link(ob)
cc.render(f"{cc.SAL}/c{C}-siluetas.png")
