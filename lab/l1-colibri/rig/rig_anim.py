# Ciclos del colibrí (ES-0023): cada ciclo es una función fase -> pose, que se hornea a una clave por fotograma.
# Las tres animaciones tocan huesos distintos a propósito: «aleteo» solo las alas; «reposo» y «avance» todo
# lo demás. Así el visor puede sumar «aleteo» encima de cualquiera de las otras dos con su propia velocidad.
import math

import numpy as np
import bpy

import rig_comun as C
from rig_comun import Y, rad

N_REPOSO, N_ALETEO, N_AVANCE = 96, 8, 48        # fotogramas por ciclo a 24 fps: 4 s, 1/3 s (3 Hz) y 2 s
Z = (0.0, 0.0, 1.0)

ALETEO = dict(medio=54.0, amplitud=50.0, torsion=20.0, retardo=(0.08, 0.18), ganancia=(0.55, 0.75))
# Muelle del método B: rad/s, amortiguamiento, subpasos por fotograma. Con zeta 0,4 y w 7,85 la cadena de 8
# resonaba en el segundo armónico (giros locales de 23°); estos valores no tienen pico de resonancia fuerte.
RETARDO = dict(w=10.5, zeta=0.5, sub=10)
# Ajustes por malla (los valores por defecto son los de la V1; 05_rig_v2.py los cambia para la V2):
# «tentaculo» en AVANCE es el giro fijo por hueso (grados, hacia atrás); lo demás son factores de escala.
AVANCE = dict(tentaculo=4.0, onda=1.0, lateral=1.0, flexion=1.0)
REPOSO = dict(tentaculo=1.0, lateral=1.0)


def onda(fase, k=1, desfase=0.0):
    return math.sin(2 * math.pi * (k * fase - desfase))


# ---------- tentáculo: dos métodos ----------

def excitacion(fase):
    """Giro que el cuerpo impone a la base del tentáculo en «avance» (grados): cabeceo y balanceo. No es senoidal pura."""
    cab = 4.0 * onda(fase) + 1.6 * onda(fase, 2, 0.1)
    bal = 3.0 * onda(fase, 1, 0.25) + 1.0 * onda(fase, 3, 0.05)
    return cab, bal


def tentaculo_onda(n, N, amp=(1.2, 1.0), crece=(0.16, 0.16), desfase=0.058):
    """Método A: onda senoidal desfasada por hueso. Ángulos locales (grados), forma (n, N+1, 2). Cierra por construcción."""
    out = np.zeros((n, N + 1, 2))
    for f in range(N + 1):
        fase = (f % N) / N
        for i in range(n):
            g = 1 + crece[0] * i
            out[i, f, 0] = amp[0] * g * (onda(fase, 1, desfase * (i + 1)) + 0.4 * onda(fase, 2, 0.1 + 2 * desfase * (i + 1)))
            out[i, f, 1] = amp[1] * (1 + crece[1] * i) * onda(fase, 1, 0.25 + desfase * (i + 1))
    return out


def tentaculo_retardo(n, N, calentamiento, w=None, zeta=None, sub=None):
    """Método B: cada hueso sigue con un muelle amortiguado la orientación de mundo del anterior.

    Simula «calentamiento» ciclos antes del que se hornea. Devuelve ángulos locales (n, N+2, 2): los N+1
    primeros son el ciclo; el último (N+1) no se usa. La costura se mide comparando el fotograma N con el 0.
    """
    w = w or RETARDO["w"]
    zeta = zeta or RETARDO["zeta"]
    sub = sub or RETARDO["sub"]
    dt = 1.0 / (C.FPS * sub)
    x = np.zeros((n + 1, 2))                         # orientación de mundo (desvío) de base y huesos
    v = np.zeros((n + 1, 2))
    wi = w * (1 - 0.03 * np.arange(n))[:, None]      # la punta, algo más blanda
    out = np.zeros((n, N + 2, 2))
    total = (calentamiento + 1) * N * sub
    for paso in range(total + sub + 1):
        fase = (paso / sub / N) % 1.0
        x[0] = excitacion(fase)
        if paso >= calentamiento * N * sub and (paso - calentamiento * N * sub) % sub == 0:
            f = (paso - calentamiento * N * sub) // sub
            if f <= N + 1:
                out[:, f] = x[1:] - x[:-1]
        a = wi ** 2 * (x[:-1] - x[1:]) - 2 * zeta * wi * v[1:]
        v[1:] += a * dt
        x[1:] += v[1:] * dt
    return out


# ---------- ciclos ----------

def pose_reposo(G, fase):
    e = G["ejes"]
    P = {"raiz": dict(loc=(0, 0, 0.004 * onda(fase, 2))),
         "columna_01": dict(rot=[(Y, rad(1.4) * onda(fase, 2))]),
         "columna_02": dict(rot=[(Y, rad(-2.2) * onda(fase, 2, 0.05))]),
         "cuello": dict(rot=[(Y, rad(-1.2) * onda(fase, 2, 0.08))]),
         "cabeza": dict(rot=[(Z, rad(2.5) * onda(fase, 1, 0.1)), (Y, rad(1.0) * onda(fase, 2, 0.2))]),
         "cola_01": dict(rot=[(Y, rad(1.5) * onda(fase, 2, 0.15)), (e["cola_01"]["h"], rad(1.5) * onda(fase, 1, 0.1))]),
         "cola_02": dict(rot=[(Y, rad(2.0) * onda(fase, 2, 0.3)), (e["cola_02"]["h"], rad(2.5) * onda(fase, 1, 0.25))])}
    n = len(G["tent"])
    for i, nom in enumerate(G["tent"]):
        f = (i + 1) / n
        P[nom] = dict(rot=[(Y, rad(0.8 + 2.6 * f) * REPOSO["tentaculo"] * onda(fase, 1, 0.10 * i)),
                           (e[nom]["h"], rad(0.8 + 3.2 * f) * REPOSO["lateral"] * onda(fase, 2, 0.25 + 0.11 * i))])
    return P


def angulo_ala(fase, A=ALETEO):
    """Apertura del ala respecto al reposo (grados): 0 es la pose del isotipo, positivo abre hacia abajo."""
    return A["medio"] - A["amplitud"] * math.cos(2 * math.pi * fase)


def pose_aleteo(G, fase, A=ALETEO):
    e = G["ejes"]
    P = {}
    th = angulo_ala(fase)
    f1 = A["ganancia"][0] * (angulo_ala(fase - A["retardo"][0]) - th)
    f2 = A["ganancia"][1] * (angulo_ala(fase - A["retardo"][1]) - angulo_ala(fase - A["retardo"][0]))
    tor = A["torsion"] * math.sin(2 * math.pi * fase)
    for lado, ala in ((1, "ala_izq"), (-1, "ala_der")):
        if ala + "_hombro" not in e:
            continue
        P[ala + "_hombro"] = dict(rot=[(e[ala + "_hombro"]["d"], lado * rad(tor)), (e[ala + "_hombro"]["f"], -lado * rad(th))])
        P[ala + "_01"] = dict(rot=[(e[ala + "_01"]["f"], -lado * rad(f1))])
        P[ala + "_02"] = dict(rot=[(e[ala + "_02"]["f"], -lado * rad(f2))])
    return P


def pose_avance(G, fase, tent):
    """tent: ángulos locales del tentáculo (n, 2) en grados para este fotograma (cabeceo, balanceo)."""
    e = G["ejes"]
    k = AVANCE["flexion"]
    P = {"raiz": dict(rot=[(Y, rad(24.0 + 2.0 * onda(fase)))], loc=(0.006 * onda(fase, 1, 0.25), 0, 0.012 * onda(fase))),
         "columna_01": dict(rot=[(Y, rad(1.0) * onda(fase, 2, 0.1))]),
         "columna_02": dict(rot=[(Y, rad(k * (6.0 + 2.0 * onda(fase, 1, 0.12))))]),
         "cuello": dict(rot=[(Y, rad(-8.0 - 1.5 * onda(fase, 1, 0.1)))]),
         "cabeza": dict(rot=[(Y, rad(-8.0 - 1.0 * onda(fase, 1, 0.15)))]),
         "cola_01": dict(rot=[(Y, rad(k * (8.0 + 2.0 * onda(fase, 1, 0.2)))), (e["cola_01"]["h"], rad(1.5) * onda(fase, 1, 0.45))]),
         "cola_02": dict(rot=[(Y, rad(k * (5.0 + 3.0 * onda(fase, 1, 0.35)))), (e["cola_02"]["h"], rad(2.5) * onda(fase, 1, 0.6))])}
    for i, nom in enumerate(G["tent"]):
        P[nom] = dict(rot=[(Y, rad(AVANCE["tentaculo"] + AVANCE["onda"] * tent[i][0])),
                           (e[nom]["h"], rad(AVANCE["lateral"] * tent[i][1]))])
    return P


def hornear(G, nombre, N, fn):
    """fn(f) -> pose. Devuelve {hueso: dict(quat=(N+1, 4), loc=(N+1, 3) o None)}; el fotograma N repite el 0."""
    arm = G["arm"]
    clip = {}
    for f in range(N + 1):
        pose = fn(f % N)
        for h, p in pose.items():
            c = clip.setdefault(h, dict(quat=np.zeros((N + 1, 4)), loc=None))
            q = np.array(C.giro_local(arm, h, p.get("rot", [])))
            if f and np.dot(q, c["quat"][f - 1]) < 0:
                q = -q
            c["quat"][f] = q
            if "loc" in p:
                if c["loc"] is None:
                    c["loc"] = np.zeros((N + 1, 3))
                c["loc"][f] = C.desplazamiento_local(arm, h, p["loc"])
    return clip


def construir_clips(G, calentamiento=4):
    n = len(G["tent"])
    B = tentaculo_retardo(n, N_AVANCE, calentamiento)
    clips = {
        "reposo": hornear(G, "reposo", N_REPOSO, lambda f: pose_reposo(G, f / N_REPOSO)),
        "aleteo": hornear(G, "aleteo", N_ALETEO, lambda f: pose_aleteo(G, f / N_ALETEO)),
        "avance": hornear(G, "avance", N_AVANCE, lambda f: pose_avance(G, f / N_AVANCE, B[:, f])),
    }
    return clips


def pose_de_clips(clips, fotogramas):
    """Pose combinada: {clip: fotograma} -> dict para rig_comun.posar (cuaterniones ya locales)."""
    P = {}
    for nom, f in fotogramas.items():
        for h, c in clips[nom].items():
            N = len(c["quat"]) - 1
            P[h] = dict(quat=tuple(c["quat"][f % N]))
            if c["loc"] is not None:
                P[h]["loc_local"] = tuple(c["loc"][f % N])
    return P


def acciones(G, clips):
    """Una acción por ciclo, cada una en su pista NLA con el nombre de la animación."""
    arm = G["arm"]
    if arm.animation_data is None:
        arm.animation_data_create()
    for nombre, clip in clips.items():
        act = bpy.data.actions.new(nombre)
        arm.animation_data.action = act          # fcurve_ensure_for_datablock exige la acción asignada
        N = len(next(iter(clip.values()))["quat"]) - 1
        fr = np.arange(N + 1, dtype=float)
        for h, c in clip.items():
            datos = [("rotation_quaternion", c["quat"])] + ([("location", c["loc"])] if c["loc"] is not None else [])
            for prop, M in datos:
                for i in range(M.shape[1]):
                    fc = act.fcurve_ensure_for_datablock(arm, 'pose.bones["%s"].%s' % (h, prop), index=i)
                    fc.keyframe_points.add(N + 1)
                    fc.keyframe_points.foreach_set("co", np.c_[fr, M[:, i]].ravel())
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
                    fc.update()
        act.use_fake_user = True
        pista = arm.animation_data.nla_tracks.new()
        pista.name = nombre
        tira = pista.strips.new(nombre, 0, act)
        tira.name = nombre
        try:
            if tira.action_slot is None and len(act.slots):
                tira.action_slot = act.slots[0]
        except Exception as ex:      # se informa, no se oculta
            print("AVISO ranura de la tira %s: %r" % (nombre, ex))
        tira.action_frame_start, tira.action_frame_end = 0, N
        tira.frame_start, tira.frame_end = 0, N
    arm.animation_data.action = None
    C.posar(arm)
