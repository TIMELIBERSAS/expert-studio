"""ES-0032 · a3 · planos con material final dentro de la luz de la experiencia.

Uso: ... -P /work/criaturas/a/a3_plano.py -- <concepto 1|2> <plano> [prueba]
Concepto 1 (colibrí natural), cuatro fotogramas 1280×720 a 96 muestras con eliminación de ruido:
  retrato · cuerpo · posterior · ala      («prueba»: 640×360 a 32 muestras)
Concepto 2: plumaje (640×400), fotograma (1280×720).
Luz: fondo casi negro, una principal lateral, contraluz de borde, relleno mínimo. Sin emisión
en el ave: todo el color es reflejo. Cada fotograma grande deja además una reducción «-640».
"""
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

arg = sys.argv[sys.argv.index("--") + 1:]
C, plano = int(arg[0]), arg[1]
prueba = len(arg) > 2 and arg[2] == "prueba"

# Encuadre: «sobre» = (t de la línea central, ancho F, dx, dz en anchos) o caja del ave con k = aire.
PLANOS = {
    (1, "retrato"): dict(estado="reposo", rz=-40, sobre=(0.84, 0.66, 0.12, -0.06), el=3, lente=110, dof=8,
                         luz=dict(principal=60, borde=230, relleno=4, alto=0.35), halo=(0.55, 0.012)),
    (1, "cuerpo"): dict(estado="reposo", rz=-30, k=1.22, dx=-0.13, dz=0.0, el=3, lente=85,
                        luz=dict(principal=85, borde=230, relleno=4, alto=0.55), halo=(0.34, 0.016)),
    (1, "posterior"): dict(estado="reposo", rz=152, k=1.25, dx=0.12, dz=0.0, el=16, lente=85,
                           luz=dict(principal=85, borde=230, relleno=4, alto=0.8), halo=(0.34, 0.016)),
    (1, "ala"): dict(estado="reposo", rz=-58, sobre=(0.60, 0.52, -0.22, 0.30), el=12, lente=110, dof=11,
                     luz=dict(principal=85, borde=260, relleno=4, alto=0.7), halo=(0.6, 0.012)),
    (2, "plumaje"): dict(estado="reposo", rz=-30, mira=(0.07, 0, 0.13), F=0.62, el=2, lente=110,
                         luz=dict(principal=70, borde=240, relleno=3, alto=0.5), halo=(0.5, 0.03),
                         foco=(0.05, 0, 0.15)),
    (2, "fotograma"): dict(estado="reposo", rz=-34, k=1.30, dx=-0.20, dz=0.0, el=0, lente=85,
                           luz=dict(principal=70, borde=260, relleno=3, alto=0.5), halo=(0.34, 0.06)),
}
P = PLANOS[(C, plano)]
grande = plano != "plumaje"
res = ((640, 360) if prueba else (1280, 720)) if grande else (640, 400)
sc = cc.limpiar(res=res, muestras=96 if (grande and not prueba) else 32)
cc.mundo((0.0015, 0.002, 0.004), 1.0)
p = ca.pose(ca.BASE[C](), P["estado"])
for k, v in P.get("pose", {}).items():
    p[k] = v
rz = math.radians(P["rz"])
raiz, cuenta = cc.construir(p, ca.mats_final(C), "ave", rotz=rz)
print("CUENTA", cuenta)
cen, _F, (lo, hi) = cc.encuadre(raiz)
prof = 0.0
if "mira" in P:
    F, m = P["F"], P["mira"]
elif "sobre" in P:
    t, F, dx, dz = P["sobre"]
    c = cc.Cuerpo(p).c(t)[0]
    m = (c[0] * math.cos(rz) + dx * F, 0.0, c[1] + dz * F)
    prof = c[0] * math.sin(rz)          # profundidad (Y) del punto de referencia: ahí va el foco
else:
    F = max(hi[0] - lo[0], (hi[1] - lo[1]) * res[0] / res[1]) * P["k"]
    m = (cen[0] + P["dx"] * F, 0.0, cen[2] + P["dz"] * F)
d = F * P["lente"] / 36
e = math.radians(P["el"])
cam = cc.camara((m[0], m[1] - d * math.cos(e), m[2] + d * math.sin(e)), m, lente=P["lente"])
if P.get("dof"):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = d + prof - P.get("foco_dy", 0.045)
    cam.data.dof.aperture_fstop = P["dof"]
ave = P.get("foco", (0, 0, 0.1))
cc.luz_experiencia(ave, k=1.3, **P["luz"])
if P["halo"]:
    q = (d + 2.5) / d
    cc.halo(cam, d + 2.5, P["halo"][0] * F * q, P["halo"][1], dx=(cen[0] - m[0]) * q, dy=(cen[2] - m[2]) * q)
suf = "-prueba" if prueba else ""
ruta = f"{cc.SAL}/c{C}-{plano}{suf}.png"
cc.render(ruta)
if grande and not prueba:
    cc.reducir(ruta, f"{cc.SAL}/c{C}-{plano}-640.png")
