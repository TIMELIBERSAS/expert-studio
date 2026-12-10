"""ES-0032 · a4 · hoja de movimiento: tres estados y cómo se sugiere el aleteo rápido.

Uso: ... -P /work/criaturas/a/a4_movimiento.py -- 1|2
Teselas: reposo vivo · despegue · desplazamiento · el aleteo (abanico de copias del ala con
opacidad según cuánto «vive» el ala en cada punto de la batida: en web serían instancias del
ala con opacidad, sin desenfoque de movimiento real).
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

C = int(sys.argv[sys.argv.index("--") + 1])
p0 = ca.BASE[C]()

if C == 1:
    T = [("1 reposo vivo", ca.pose(p0, "reposo"), -24, 4),
         ("2 despegue", ca.pose(p0, "despegue"), -24, 4),
         ("3 desplazamiento", ca.pose(p0, "desplazamiento"), -18, 6),
         ("aleteo: el ocho, ala invertida atrás", ca.con(p0, alas=ca.ocho(), cola_abanico=64, cola_cabeceo=26),
          -30, 30)]
    luz = dict(principal=60, borde=190, relleno=3)
else:
    T = [("1 reposo vivo: cerrada", ca.pose(p0, "reposo"), -28, 2),
         ("2 despegue", ca.pose(p0, "despegue"), -28, 4),
         ("3 desplazamiento: la cola dibuja", ca.pose(p0, "desplazamiento"), -14, 8),
         ("aleteo: el ocho, ala invertida atrás", ca.con(p0, alas=ca.ocho(), cola_abanico=40, cola_cabeceo=20,
                                                         cola_L=[0.10, 0.13, 0.17, 0.25, 0.25]), -30, 30)]
    luz = dict(principal=70, borde=260, relleno=3)

sc = cc.limpiar(res=(320, 320), muestras=32)
cc.mundo((0.0015, 0.002, 0.004), 1.0)
mats = ca.mats_final(C)
cc.luz_experiencia((0, 0, 0.05), k=1.4, **luz)
rutas = []
for i, (rot, p, rz, el) in enumerate(T):
    raiz, _ = cc.construir(p, mats, "ave", rotz=math.radians(rz))
    mira, F, _caja = cc.encuadre(raiz, margen=1.22)
    d = F * 85 / 36
    e = math.radians(el)
    cam = cc.camara((mira[0], mira[1] - d * math.cos(e), mira[2] + d * math.sin(e)), mira, lente=85)
    if C == 2:
        cc.halo(cam, d + 2.5, 0.46 * F * (d + 2.5) / d, 0.05)
    cc.rotulo(cam, f"C{C} · {rot}", alto=0.05)
    rutas.append(cc.render(f"{cc.TMP}/c{C}-mov-{i}.png"))
    cc.borrar(raiz)
    for o in [o for o in sc.objects if o.type in ("CAMERA", "FONT") or o.name.startswith("halo")]:
        bpy.data.objects.remove(o)
cc.hoja(rutas, 2, f"{cc.SAL}/c{C}-movimiento.png")
