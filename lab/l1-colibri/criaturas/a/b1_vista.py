"""ES-0032 · b1 · una vista de la hoja de personaje (o de la hoja de materiales) en Cycles.

Uso: ... -P /work/criaturas/a/b1_vista.py -- <vista> [material] [prueba]
Vistas: frontal · trescuartos · dorsal · perfil · cabeza · ala · ojo (640×480, 64 muestras)
        parche (640×360, el encuadre de la hoja de materiales)
Material: optico (por defecto) · laca · cristal · satinado.
Mismo modelo en todas: solo cambian la pose de alas (alzadas / extendidas) y la cámara.
Fondo azul noche; principal lateral, contraluz rosado cálido, relleno mínimo. Sin emisión en el ave.
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

arg = sys.argv[sys.argv.index("--") + 1:]
vista = arg[0]
material = next((a for a in arg[1:] if a in ca.MATERIALES), "optico")
prueba = "prueba" in arg

NOCHE = (0.0026, 0.0048, 0.018)
ROSA = (1.0, 0.70, 0.66)
# estado, giro (rx, rz en grados), encuadre: k (aire sobre la caja) o sobre=(t, F, dx, dz); el, lente, luz
V = {
    "frontal": dict(estado="extendido", rx=0, rz=-90, k=1.16, el=0, lente=85, alto=0.6),
    "trescuartos": dict(estado="reposo", rx=0, rz=-34, k=1.16, el=3, lente=85, alto=0.30),
    "dorsal": dict(estado="plano", rx=90, rz=0, k=1.16, el=0, lente=85, alto=0.6),
    "perfil": dict(estado="reposo", rx=0, rz=0, k=1.16, el=0, lente=85, alto=0.55),
    "cabeza": dict(estado="reposo", rx=0, rz=-38, sobre=(0.86, 0.50, 0.13, -0.04), el=3, lente=110, alto=0.35,
                   dof=11),
    "ala": dict(estado="reposo", rx=0, rz=-34, sobre=(0.60, 0.85, -0.26, 0.36), el=6, lente=110, alto=0.7),
    "ojo": dict(estado="reposo", rx=0, rz=-50, sobre=(0.925, 0.16, 0.0, 0.07), el=4, lente=110, alto=0.35, dof=11),
    "parche": dict(estado="reposo", rx=0, rz=-36, sobre=(0.70, 0.78, -0.06, 0.10), el=3, lente=110, alto=0.45),
}[vista]

res = (640, 360) if vista == "parche" else (640, 480)
if prueba:
    res = (res[0] // 2, res[1] // 2)
sc = cc.limpiar(res=res, muestras=24 if prueba else 64)
cc.mundo(NOCHE, 1.0)
p = ca.pose(ca.BASE[1](), V["estado"])
raiz, cuenta = cc.construir(p, ca.mats_natural(material), "ave")
raiz.rotation_euler = (math.radians(V["rx"]), 0, math.radians(V["rz"]))
print("CUENTA", cuenta)
cen, _F, (lo, hi) = cc.encuadre(raiz)
prof = 0.0
if "sobre" in V:
    t, F, dx, dz = V["sobre"]
    c = cc.Cuerpo(p).c(t)[0]
    rz = math.radians(V["rz"])
    m = (c[0] * math.cos(rz) + dx * F, 0.0, c[1] + dz * F)
    prof = c[0] * math.sin(rz)
else:
    F = max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * V["k"]
    m = cen
d = F * V["lente"] / 36 + 0.6
lente = V["lente"] * d / (d - 0.6)      # cámara 0,6 más lejos con el mismo encuadre: menos deformación
e = math.radians(V["el"])
cam = cc.camara((m[0], m[1] - d * math.cos(e), m[2] + d * math.sin(e)), m, lente=lente)
if V.get("dof"):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = d + prof - 0.05
    cam.data.dof.aperture_fstop = V["dof"]
cc.luz_experiencia((cen[0], 0, cen[2]), k=1.3, principal=50, borde=250, relleno=5, alto=V["alto"],
                   color_borde=ROSA)
suf = "" if material == "optico" else f"-{material}"
cc.render(f"{cc.SAL}/n-{vista}{suf}{'-prueba' if prueba else ''}.png")
