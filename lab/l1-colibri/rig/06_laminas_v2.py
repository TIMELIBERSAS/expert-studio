# Láminas de la V2 (≤ 640 px, Workbench). Reutiliza las funciones de 02_laminas.py.
# Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/06_laminas_v2.py -- [nivel] [nombres...]
# Nombres: esqueleto ciclos comparacion fallos. Lee /work/out/v2/rig_v2_<nivel>.blend y, para comparar, /work/out/rig.blend (V1).
import importlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import rig_comun as C
import rig_anim as A
import rig_v2 as V2

T = importlib.import_module("02_laminas")
S = T.S
T.OUT = "/work/out/v2/laminas"
os.makedirs(T.OUT, exist_ok=True)
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
NIVEL = args[0] if args and args[0] in ("heroe", "movil") else "heroe"
pedir = [a for a in args if a not in ("heroe", "movil")]
SUF = "" if NIVEL == "heroe" else "-" + NIVEL


def abrir_v2():
    T.abrir(NIVEL, blend="/work/out/v2/rig_v2_%s.blend" % NIVEL, npz="/work/out/v2/rig_v2_%s.npz" % NIVEL,
            analizar=V2.analizar)
    S["nivel"] = "v2"


def abrir_v1():
    T.abrir("heroe" if NIVEL == "heroe" else "movil")
    S["nivel"] = "v1"


def medidas_v2():
    with open("/work/out/v2/medidas_rig_v2_%s.json" % NIVEL, encoding="utf-8") as fh:
        return json.load(fh)


def calor(pose, vista, w, h, escala, centro, rot):
    """Pose con los pesos finales, pintada por estiramiento de aristas (rojo = cambia 25 % o más)."""
    M = T.medidor()
    _, V = M.medir(pose)
    for k, o in S["piezas"].items():
        T.pintar(o, T.rampa(M.por_vertice(k, V[k]) / 0.25 * 0.999))
    return T.rotular(T.toma(T.todas(), vista[0], vista[1], w, h, escala=escala, centro=centro, modo="vertice"), rot, alto=10)


def L_esqueleto():
    abrir_v2()
    hv = T.huesos_visibles()
    C.posar(S["arm"])
    fila = []
    for az, el, rot in ((0, 0, "V2 perfil"), (40, 15, "tres cuartos"), (90, 5, "de frente"), (0, 89, "desde arriba")):
        m = T.toma(T.todas(), az, el, 158, 190, escala=1.12, centro=(0, 0, 0))
        m = T.FONDO * 0.5 + m * 0.5
        b = T.toma(hv, az, el, 158, 190, escala=1.12, centro=(0, 0, 0), alfa=True)
        fila.append(T.rotular(m * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:], rot, alto=10))
    for o in hv:
        import bpy
        bpy.data.objects.remove(o)
    D, nom = S["D"], S["nom"]
    fila2 = []
    for hueso, vista, esc, cen in (("ala_izq_hombro", (150, 35), 0.7, (0.0, 0.1, 0.1)), ("cuello", (20, 10), 0.6, (0.15, 0, 0.05)),
                                   ("cola_01", (200, 10), 0.8, (-0.1, 0, -0.2)), ("tentaculo_01", (20, 0), 0.6, (0.05, 0, -0.2))):
        j = nom.index(hueso)
        for k, o in S["piezas"].items():
            T.pintar(o, T.rampa(D["Wfin/" + k][:, j]))
        fila2.append(T.rotular(T.toma(T.todas(), vista[0], vista[1], 158, 170, escala=esc, centro=cen, modo="vertice"),
                               "peso: " + hueso, alto=10))
    T.guardar("12-v2-esqueleto-y-pesos" + SUF, T.mosaico([fila, fila2]))


def L_ciclos():
    abrir_v2()
    filas = []
    for clip, capas, fots, vista, esc in (("reposo", ("reposo",), (0, 24, 48, 72), (25, 10), 1.2),
                                          ("aleteo", ("aleteo",), (0, 2, 4, 6), (55, 18), 1.55),
                                          ("avance", ("avance", "aleteo"), (0, 12, 24, 36), (20, 8), 1.3)):
        fila = []
        for f in fots:
            T.pose_clip(**{c: f for c in capas})
            fila.append(T.rotular(T.toma(T.todas(), vista[0], vista[1], 158, 150, escala=esc, centro=(-0.02, 0, 0)),
                                  "%s f%d" % (clip, f), alto=10))
        filas.append(fila)
    C.posar(S["arm"])
    T.guardar("13-v2-ciclos" + SUF, T.mosaico(filas))


def L_comparacion():
    """Misma prueba en V1 (arriba) y V2 (abajo), con los pesos finales de cada una."""
    filas = []
    for ver in ("v1", "v2"):
        (abrir_v1 if ver == "v1" else abrir_v2)()
        G = S["G"]
        PR = C.poses_de_prueba(G)
        ala = 100 if ver == "v1" else 80
        casos = [(C.pose_alas(G, ala), "%s hombro, ala %d" % (ver.upper(), ala), (150, 30), 0.55, (0.03, 0.03, 0.02)),
                 (C.pose_alas(G, ala), "hombro por delante", (60, 5), 0.55, (0.03, 0.03, 0.0)),
                 (PR["cuello"], "cuello 18 + cabeza 14", (0, 10), 0.5, (0.17, 0, 0.06)),
                 (PR["tentaculo_enrosca"], "tentaculo -12/hueso", (10, 0), 0.62, (0.03, 0, -0.22))]
        filas.append([calor(p, v, 158, 170, e, c, r) for p, r, v, e, c in casos])
        C.posar(S["arm"])
    T.guardar("14-v1-frente-a-v2" + SUF, T.mosaico(filas))


def L_fallos():
    """Lo que sigue fallando en la V2: cada toma es una pose medida en medidas_rig_v2_<nivel>.json."""
    abrir_v2()
    G = S["G"]
    PR = C.poses_de_prueba(G)
    lo, hi = medidas_v2()["recorridos"]["tentaculo_perfil_por_hueso"]["libre"]
    casos = [(C.pose_alas(G, 80), "manguito, ala a 80", (30, -35), 0.5, (0.03, 0.05, -0.02)),
             (C.pose_alas(G, -40), "manguito, ala a -40", (150, 40), 0.5, (0.03, 0.05, 0.05)),
             (PR["cuello"], "cuello 18 + 14", (0, 10), 0.42, (0.2, 0, 0.07)),
             (C.pose_tentaculo(G, hi + 3), "tentaculo %d/hueso" % (hi + 3), (200, 5), 0.7, (-0.02, 0, -0.25))]
    tiles = [calor(p, v, 158, 200, e, c, r) for p, r, v, e, c in casos]
    C.posar(S["arm"])
    T.guardar("15-v2-fallos" + SUF, T.mosaico([tiles]))


LAMINAS = dict(esqueleto=L_esqueleto, ciclos=L_ciclos, comparacion=L_comparacion, fallos=L_fallos)
for k in (pedir or LAMINAS):
    LAMINAS[k]()
if os.path.exists(T.OUT + "/_tmp.png"):
    os.remove(T.OUT + "/_tmp.png")
print("LISTO laminas V2")
