"""ES-0032 · b2 · estudio anatómico sobre la misma silueta del modelo.

Uso: ... -P /work/criaturas/a/b2_anatomia.py
Panel 1 (dorsal, alas extendidas): silueta translúcida + esqueleto simplificado del ala
  (húmero corto, antebrazo corto, mano larga) + reparto de longitudes del propio modelo.
Panel 2 (tres cuartos): tractos de plumas por color.
Las proporciones salen del modelo (se escriben en salida/anatomia.json); son decisiones de diseño
orientadas por la investigación, no medidas de un espécimen.
"""
import json
import math
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

NOCHE = (0.0026, 0.0048, 0.018)
RES = (640, 480)
TINTA = (0.62, 0.68, 0.80)
C = {"humero": (1.0, 0.55, 0.25), "antebrazo": (1.0, 0.85, 0.35), "mano": (0.45, 0.95, 0.85),
     "plumas": (0.55, 0.45, 0.95), "eje": (0.75, 0.8, 0.9)}


def ghost(nombre, color, alfa):
    m, nt, out = cc._nuevo(nombre)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt.nodes.new("ShaderNodeMixShader")
    mx.inputs[0].default_value = alfa
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def tubo(raiz, pts, r, color, nombre):
    P = np.array(pts, float)
    if len(P) == 2:
        P = np.linspace(P[0], P[1], 6)
    V, F = cc._tubo(P, np.full(len(P), r), np.full(len(P), r), lados=8)
    a = cc.Acum()
    a.add(V, F, 0.5, 0.5, 0.5)
    ob = a.objeto(nombre)
    ob.data.materials.append(cc.mat_plano(nombre, color))
    ob.parent = raiz
    return ob


# ------------------------------------------------------------------ panel 1: esqueleto del ala
sc = cc.limpiar(res=RES, muestras=24)
sc.cycles.use_denoising = False
cc.mundo(NOCHE, 1.0)
p = ca.pose(ca.BASE[1](), "plano")
raiz, _ = cc.construir(p, cc.mats_uniforme(ghost("silueta", (0.05, 0.10, 0.30), 0.30)), "ave", contorno=False)
cu = cc.Cuerpo(p)
est = p["alas"][0]
med = {}
for lado in "di":
    H = cc.huesos_ala(cu, p, est, lado)
    tubo(raiz, H[0:2], 0.0080, C["humero"], "humero")
    tubo(raiz, H[1:3], 0.0068, C["antebrazo"], "antebrazo")
    tubo(raiz, H[2:4], 0.0060, C["mano"], "mano")
    tubo(raiz, H[3:5], 0.0022, C["plumas"], "plumas")
    if lado == "d":
        L = [float(np.linalg.norm(H[i + 1] - H[i])) for i in range(4)]
        tot = sum(L)
        med = {"humero": L[0] / tot, "antebrazo": L[1] / tot, "mano": L[2] / tot, "primarias_mas_alla": L[3] / tot}
        Hd = H
ts = np.linspace(0.02, 0.97, 30)
eje = cu.c(ts)
tubo(raiz, [(x, 0, z) for x, z in eje], 0.003, C["eje"], "eje")
c1 = cu.c(1.0)[0]
a = math.radians(p["ang_pico"])
punta = (c1[0] + p["pico_L"] * math.cos(a), 0, c1[1] + p["pico_L"] * math.sin(a))
tubo(raiz, [(c1[0], 0, c1[1]), punta], 0.002, C["eje"], "pico-eje")
raiz.rotation_euler = (math.radians(90), 0, 0)
cen, _F, (lo, hi) = cc.encuadre(raiz)
F = max(hi[0] - lo[0], (hi[1] - lo[1]) * RES[0] / RES[1]) * 1.20
m = (cen[0] - 0.13 * F, 0, cen[2] + 0.03 * F)
cam = cc.camara((m[0], -5, m[2]), m, orto=F)
R = np.array(raiz.rotation_euler.to_matrix())


def loc(P):
    w = R @ np.array(P, float)
    return np.array([w[0] - m[0], w[2] - m[2]])


g, t = F * 0.0022, F * 0.026
x0 = -F * 0.47
cc.texto_cam(cam, "Esqueleto simplificado del ala (dorsal)", x0, F * 0.33, t * 1.15, TINTA)
filas = [("húmero", "humero", Hd[0:2].mean(0)), ("radio-cúbito", "antebrazo", Hd[1:3].mean(0)),
         ("mano: carpometacarpo y dedos", "mano", Hd[2:4].mean(0)),
         ("primarias más allá del hueso", "primarias_mas_alla", Hd[3:5].mean(0))]
for i, (nom, k, P) in enumerate(filas):
    y = F * 0.27 - i * t * 1.5
    col = C[{"primarias_mas_alla": "plumas"}.get(k, k)]
    cc.texto_cam(cam, f"{nom} · {med[k] * 100:.0f} %", x0, y, t, col)
# proporciones del cuerpo sobre el eje (pico · cabeza y cuello · tronco · cola)
xs = {"pico": loc(punta)[0], "base": loc((c1[0], 0, c1[1]))[0],
      "hombro": loc((*cu.c(0.60)[0][:1], 0, cu.c(0.60)[0][1]))[0], "rab": loc((*cu.c(0.0)[0][:1], 0, cu.c(0.0)[0][1]))[0],
      "cola": lo[0] - m[0]}
yb = -F * 0.29
tramos = [("cola", xs["cola"], xs["rab"]), ("tronco", xs["rab"], xs["hombro"]),
          ("cabeza y cuello", xs["hombro"], xs["base"]), ("pico", xs["base"], xs["pico"])]
largo = xs["pico"] - xs["cola"]
for j, (nom, xa, xb) in enumerate(tramos):
    cc.linea_cam(cam, (xa + g * 2, yb), (xb - g * 2, yb), g * 1.6, TINTA)
    cc.linea_cam(cam, (xa, yb - t * 0.4), (xa, yb + t * 0.4), g, TINTA)
    cc.texto_cam(cam, f"{nom} {abs(xb - xa) / largo * 100:.0f} %", (xa + xb) / 2,
                 yb - t * (1.3 if j % 2 == 0 else 2.5), t * 0.8, TINTA, centro=True)
    med["largo_" + nom.split()[0]] = abs(xb - xa) / largo
cc.linea_cam(cam, (xs["pico"], yb - t * 0.4), (xs["pico"], yb + t * 0.4), g, TINTA)
r1 = cc.render(f"{cc.TMP}/anat-1.png")
with open(f"{cc.SAL}/anatomia.json", "w") as fh:
    json.dump({"origen": "proporciones del modelo de concepto (b2_anatomia.py); no son medidas de espécimen",
               "fracciones": med, "primarias": 10, "secundarias": 6, "rectrices": 10}, fh, indent=1)

# ------------------------------------------------------------------ panel 2: tractos
sc = cc.limpiar(res=RES, muestras=32)
cc.mundo(NOCHE, 1.0)
T = {"corona y contorno dorsal": (0.10, 0.28, 0.85), "contorno ventral": (0.45, 0.60, 0.90),
     "garganta (gorguera)": (0.10, 0.80, 0.85), "coberteras": (0.25, 0.75, 0.40),
     "10 primarias": (0.95, 0.55, 0.20), "6 secundarias": (0.95, 0.85, 0.30), "10 rectrices": (0.70, 0.40, 0.95)}


def por_zona(nombre, tramos_):
    mt, nt, out = cc._nuevo(nombre)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "pluma"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at.outputs["Color"], sep.inputs[0])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT" if len(tramos_) > 2 else "LINEAR"
    el = cr.color_ramp.elements
    while len(el) < len(tramos_):
        el.new(0.5)
    for e_, (pos, col) in zip(el, tramos_):
        e_.position = pos
        e_.color = (*col, 1)
    nt.links.new(sep.outputs[2], cr.inputs[0])
    b = cc._principled(nt, Roughness=0.6)
    nt.links.new(cr.outputs[0], b.inputs["Base Color"])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return mt


def liso(nombre, col):
    return cc.mat_simple(nombre, **{"Base Color": (*col, 1), "Roughness": 0.6})


mats = cc.mats_arcilla()
mats["contorno"] = por_zona("t-contorno", [(0.55, T["corona y contorno dorsal"]), (0.85, T["contorno ventral"])])
mats["gorguera"] = liso("t-gorguera", T["garganta (gorguera)"])
mats["coberteras"] = liso("t-coberteras", T["coberteras"])
mats["vuelo"] = por_zona("t-vuelo", [(0.0, T["10 primarias"]), (0.25, T["6 secundarias"]), (0.75, T["10 rectrices"])])
p = ca.pose(ca.BASE[1](), "reposo")
raiz, _ = cc.construir(p, mats, "ave", rotz=math.radians(-34))
cen, _F, (lo, hi) = cc.encuadre(raiz)
F = max(hi[0] - lo[0], (hi[1] - lo[1]) * RES[0] / RES[1]) * 1.18
m = (cen[0] - 0.14 * F, 0, cen[2])
cam = cc.camara((m[0], -5, m[2]), m, orto=F)
cc.luz_experiencia((cen[0], 0, cen[2]), k=1.3, principal=38, borde=90, relleno=10, alto=0.6)
t = F * 0.026
x0 = -F * 0.47
cc.texto_cam(cam, "Tractos de plumas", x0, F * 0.33, t * 1.15, TINTA)
for i, (nom, col) in enumerate(T.items()):
    cc.texto_cam(cam, nom, x0, F * 0.27 - i * t * 1.5, t, col)
r2 = cc.render(f"{cc.TMP}/anat-2.png")
cc.hoja([r1, r2], 2, f"{cc.SAL}/anatomia.png")
cc.reducir(f"{cc.SAL}/anatomia.png", f"{cc.SAL}/anatomia-640.png")
