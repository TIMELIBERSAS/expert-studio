"""ES-0037 · u1 · un fotograma del colibrí dentro del universo (Cycles, 16:9).

Uso: ... -P /work/criaturas/a/u1_fotograma.py -- <f02|f03|f04|f05|universo> [prueba] [doble]
El ave es el modelo unificado de ES-0036 (universo.ave); «doble» usa el de ES-0032 y añade -doble al nombre.
Escribe salida/<nombre>.png (1280×720; f03 a 960×540) y, con «prueba», salida/<nombre>-prueba.png (480×270).
La escena es universo.construir(); cada fotograma solo fija el plato, la pose, la cámara y la luz.
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import criatura_comun as cc  # noqa: E402
import universo as un  # noqa: E402

arg = sys.argv[sys.argv.index("--") + 1:]
cual = arg[0]
prueba = "prueba" in arg
modelo = "doble" if "doble" in arg else "unificado"
ROSA = (1.0, 0.66, 0.60)
NOMBRE = {"f02": "f02-revelacion", "f03": "f03-vida", "f04": "f04-movimiento", "f05": "f05-ecosistema",
          "universo": "universo"}

# plato: dónde se rueda y hacia dónde mira la cámara (mundo). ave: estado y giro (rx, rz) y posición local.
# encuadre: sobre=(t, F, dx, dz) centra en el punto t del eje del ave con ancho de cuadro F;
#           k=aire sobre la caja del ave; libre=(posición, mira) de cámara en el marco del plato.
# luz: principal, borde, relleno (vatios), alto; extra: [(posición local, vatios, tamaño, color)].
F = {
    "f03": dict(plato=((-3.0, 0.0, 0.1), (-1.9, 13.0, 0.5)), estado="reposo", rz=-58, sobre=(0.88, 0.66, 0.13, -0.02),
                lente=105, el=-7, fstop=4.0, res=(960, 540), muestras=24, luz=dict(principal=75, borde=300, relleno=9, alto=0.35),
                extra=[((0.5, -1.6, 0.35), 9, 0.25, (1.0, 0.95, 0.9))]),
    "f02": dict(plato=((-2.0, 0.0, 0.6), (-11.0, 15.0, 4.55)), estado="reposo", rz=-22, k=1.35, lente=85, el=-4,
                fstop=5.6, exp=1.4, luz=dict(principal=0.3, borde=190, relleno=0.2, alto=0.3, color=(1.0, 0.36, 0.22)),
                extra=[((-1.0, 1.5, 0.9), 90, 0.4, (1.0, 0.40, 0.28)), ((0.0, 1.6, -0.7), 45, 0.5, (0.75, 0.55, 1.0))]),
    "f05": dict(plato=((0.0, -3.4, 0.2), (0.25, 10.0, 0.75)), estado="reposo", rz=40, loc=(-0.86, 2.7, -0.36),
                libre=((0, 0, 0), (0, 10, 0)), lente=30, fstop=8.0, muestras=24,
                luz=dict(principal=70, borde=380, relleno=8, alto=0.5, lado=-1)),
    "f04": dict(plato=((-4.0, -3.0, 0.5), (3.1, 7.0, -0.2)), estado="desplazamiento", rz=22, k=1.45, des=(0.17, 0.04),
                lente=60, el=4, fstop=4.0, res=(960, 540), muestras=24,
                luz=dict(principal=60, borde=340, relleno=7, alto=0.5, lado=-1)),
    "universo": dict(plato=((0.0, -3.4, 0.2), (0.25, 10.0, 0.75)), libre=((0, 0, 0), (0, 10, 0)), lente=30),
}[cual]

# el tope de 600 s por ejecución en CPU compartida manda sobre resolución y muestras; OIDN limpia el resto
res = (480, 270) if prueba else F.get("res", (1280, 720))
sc = cc.limpiar(res=res, muestras=16 if prueba else F.get("muestras", 32))
sc.cycles.max_bounces = 10
sc.cycles.transmission_bounces = 10
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception as e:  # noqa: BLE001
    print("AVISO look:", e)
sc.view_settings.exposure = F.get("exp", 0.0)
cc.mundo(un.NOCHE, 1.0)
un.construir()
pl = un.plato(*F["plato"])

foco = None
if "estado" in F:
    raiz, eje = un.ave(F["estado"], modelo=modelo)
    raiz.rotation_euler = (math.radians(F.get("rx", 0)), 0, math.radians(F["rz"]))
    cen, _a, (lo, hi) = cc.encuadre(raiz)
    loc = F.get("loc", (0, 0, 0))
    raiz.location = loc
    raiz.parent = pl
    c_luz = (cen[0] + loc[0], loc[1], cen[2] + loc[2])
    L = F["luz"]
    luces = cc.luz_experiencia(c_luz, k=1.3, lado=L.get("lado", 1), principal=L["principal"], borde=L["borde"],
                               relleno=L["relleno"], alto=L["alto"], color_borde=L.get("color", ROSA))
    for pos, w, tam, col in F.get("extra", []):
        p = tuple(c_luz[i] + pos[i] * 1.3 for i in range(3))
        luces.append(cc.area("extra", p, c_luz, w * 1.69, tam * 1.3, col))
    for o in luces:
        o.parent = pl

if "libre" in F:
    pos, mira = F["libre"]
    cam = cc.camara(pos, mira, lente=F["lente"])
    if "estado" in F:
        foco = math.dist(pos, c_luz)
else:
    prof = 0.0
    if "sobre" in F:
        t, ancho, dx, dz = F["sobre"]
        c = eje(t)
        rz = math.radians(F["rz"])
        m = (c[0] * math.cos(rz) + dx * ancho, 0.0, c[1] + dz * ancho)
        prof = c[0] * math.sin(rz)
    else:
        ancho = max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * F["k"]
        des = F.get("des", (0.0, 0.0))          # desplaza el encuadre en fracciones del ancho de cuadro
        m = (cen[0] + des[0] * ancho, 0.0, cen[2] + des[1] * ancho)
    d = ancho * F["lente"] / 36
    e = math.radians(F.get("el", 0))
    cam = cc.camara((m[0], m[1] - d * math.cos(e), m[2] + d * math.sin(e)), m, lente=F["lente"])
    foco = d + prof - 0.03
cam.data.clip_end = 400
cam.parent = pl
if foco and F.get("fstop"):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = foco
    cam.data.dof.aperture_fstop = F["fstop"]
    cam.data.dof.aperture_blades = 0

suf = ("-doble" if modelo == "doble" else "") + ("-prueba" if prueba else "")
crudo = cc.render(f"{cc.TMP}/{NOMBRE[cual]}{suf}-crudo.png")
un.acabado(crudo, f"{cc.SAL}/{NOMBRE[cual]}{suf}.png")
