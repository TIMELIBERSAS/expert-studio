# Rig reaplicable del colibrí: esqueleto + pesos + tres ciclos + medidas + GLB con skin.
# Uso (dentro de la jaula):
#   blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/01_rig.py -- <glb de entrada> [nivel]
# «nivel» (heroe, movil…) se deduce del nombre del archivo si no se da. Salidas en /work/out/:
#   colibri_rig_<nivel>.glb, rig.blend (heroe) o rig_<nivel>.blend, rig_<nivel>.npz y medidas_rig_<nivel>.json
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy

import rig_comun as C
import rig_anim as A
import glb_leer as L

t0 = time.time()
args = sys.argv[sys.argv.index("--") + 1:]
ENTRADA = args[0]
NIVEL = args[1] if len(args) > 1 else next((k for k in ("heroe", "movil", "lejano") if k in os.path.basename(ENTRADA)), "malla")
OUT = "/work/out"
os.makedirs(OUT + "/variantes", exist_ok=True)
bpy.context.scene.render.fps = C.FPS
R = dict(encargo="ES-0023", blender=bpy.app.version_string, entrada=ENTRADA, nivel=NIVEL, fps=C.FPS,
         config={k: v for k, v in C.CONFIG.items()})


def nota(k, v):
    R[k] = v
    print("MEDIDA %s (%.1f s)" % (k, time.time() - t0))


def volcar(R, ruta):
    """JSON con una línea por medida de segundo nivel: legible y con diferencias cortas."""
    L_ = []
    for k, v in R.items():
        if isinstance(v, dict):
            L_.append(' "%s": {\n%s\n }' % (k, ",\n".join('  %s: %s' % (json.dumps(a, ensure_ascii=False), json.dumps(b, ensure_ascii=False))
                                                        for a, b in v.items())))
        else:
            L_.append(' "%s": %s' % (k, json.dumps(v, ensure_ascii=False)))
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(L_) + "\n}\n")


# 1. Entrada y esqueleto
piezas, cuenta = C.importar(ENTRADA)
nota("piezas", cuenta)
G = C.analizar(piezas)
arm = G["arm"] = C.crear_esqueleto(G)
nom = G["nombres"]
nota("esqueleto", dict(
    huesos=len(nom), deforman=sum(1 for h in G["huesos"] if h[5]), nombres=nom,
    padres={h[0]: h[3] for h in G["huesos"]},
    largos={n: round(G["ejes"][n]["largo"], 4) for n in nom},
    linea_media=dict(largo=round(G["s_pico"], 4), base_tentaculo=round(G["sT"], 4),
                     largo_tentaculo=round(G["sT"], 4), largo_tronco_y_cabeza=round(G["s_pico"] - G["sT"], 4))))

# 2. Pesos automáticos (calor de hueso), tal como salen
C.pesos_automaticos(arm, piezas)
W_auto = {k: C.leer_pesos(o, nom) for k, o in piezas.items()}
propios = dict(cuerpo=["columna", "cuello", "cabeza", "tentaculo"], ala_izq=["ala_izq"], ala_der=["ala_der"],
               cola=["cola", "columna_02"], ventosas=["tentaculo", "columna_02"])
auto = {}
for k, W in W_auto.items():
    nz = (W > 0).sum(1)
    mio = np.array([any(n.startswith(p) for p in propios[k]) for n in nom])
    auto[k] = dict(vertices=int(len(W)), sin_peso=int((nz == 0).sum()), influencias_max=int(nz.max()),
                   con_mas_de_4=int((nz > 4).sum()), influencias_media=round(float(nz.mean()), 2),
                   peso_en_huesos_ajenos=round(float(W[:, ~mio].sum() / max(W.sum(), 1e-9)), 4),
                   vertices_con_hueso_ajeno_mayor_10pct=int((W[:, ~mio].sum(1) > 0.1).sum()))
nota("pesos_automaticos", auto)

M = C.Medidor(G, piezas)
PRUEBAS = C.poses_de_prueba(G)
nota("deformacion_automaticos", {p: M.medir(pose)[0] for p, pose in PRUEBAS.items()})

# 3. Pesos corregidos por código
W_fin = C.pesos_corregidos(G, piezas, W_auto)
for k, o in piezas.items():
    C.escribir_pesos(o, W_fin[k], nom)
C.posar(arm)
fin = {}
for k, o in piezas.items():
    W = C.leer_pesos(o, nom)
    nz = (W > 0).sum(1)
    fin[k] = dict(vertices=int(len(W)), sin_peso=int((nz == 0).sum()), influencias_max=int(nz.max()),
                  influencias_media=round(float(nz.mean()), 2), suma_min=round(float(W.sum(1).min()), 5),
                  suma_max=round(float(W.sum(1).max()), 5))
fin["cuello_y_cabeza_con_pesos_automaticos"] = G["cuello_automatico"]
nota("pesos_corregidos", fin)
del fin["cuello_y_cabeza_con_pesos_automaticos"]
if max(v["influencias_max"] for v in fin.values()) > 4 or any(v["sin_peso"] for v in fin.values()):
    raise SystemExit("Pesos fuera de contrato: más de 4 influencias o vértices sin peso")
nota("deformacion_corregidos", {p: M.medir(pose)[0] for p, pose in PRUEBAS.items()})

# 4. Tentáculo: onda (A) frente a seguimiento con retardo (B)
n, N = len(G["tent"]), A.N_AVANCE
punta = arm.pose.bones[G["tent"][-1]]


def trayectoria(X):
    """Posición de la punta del tentáculo (espacio del esqueleto) en cada fotograma del ciclo de avance."""
    out = np.zeros((N + 1, 3))
    for f in range(N + 1):
        C.posar(arm, A.pose_avance(G, (f % N) / N, X[:, f]))
        out[f] = punta.tail
    return out


def reducir(X, paso):
    f = np.arange(N + 1)
    return np.stack([np.stack([np.interp(f, f[::paso], X[i, ::paso, c]) for c in (0, 1)], -1) for i in range(n)])


XA = A.tentaculo_onda(n, N)
tent = dict(parametros_retardo=A.RETARDO, largo_tentaculo=round(G["sT"], 4), metodos={})
costura = {}
for cal in (0, 1, 2, 4, 8):
    X = A.tentaculo_retardo(n, N, cal)
    costura[str(cal)] = dict(angulo_max_grados=round(float(np.abs(X[:, N] - X[:, 0]).max()), 4),
                             salto_velocidad_max_grados=round(float(np.abs((X[:, N + 1] - X[:, N]) - (X[:, 1] - X[:, 0])).max()), 4))
XB = A.tentaculo_retardo(n, N, 4)[:, :N + 1]
XB_cerrado = XB.copy()
XB_cerrado[:, N] = XB[:, 0]
for clave, X in (("A_onda", XA), ("B_retardo", XB_cerrado)):
    P = trayectoria(X)
    paso_a_paso = np.linalg.norm(np.diff(P, axis=0), axis=1)
    arm_ = np.abs(np.fft.rfft(X[:, :N, 0], axis=1))[:, 1:]
    d = dict(costura_angulo_grados=round(float(np.abs(X[:, N] - X[:, 0]).max()), 4),
             angulo_local_max_grados=round(float(np.abs(X).max()), 2),
             punta_recorrido=round(float(paso_a_paso.sum()), 4),
             punta_extension=[round(float(x), 4) for x in (P.max(0) - P.min(0))],
             energia_fuera_del_primer_armonico=round(float((arm_[:, 1:] ** 2).sum() / (arm_ ** 2).sum()), 4),
             reduccion={})
    for paso in (2, 3, 4, 6, 8):
        Xr = reducir(X, paso)
        Pr = trayectoria(Xr)
        d["reduccion"][str(paso)] = dict(claves_por_canal=N // paso + 1,
                                         angulo_error_max_grados=round(float(np.abs(Xr - X).max()), 3),
                                         punta_error_max=round(float(np.linalg.norm(Pr - P, axis=1).max()), 5))
    tent["metodos"][clave] = d
tent["costura_B_por_ciclos_de_calentamiento"] = costura
nota("tentaculo", tent)

# 5. Ciclos horneados
clips = A.construir_clips(G, calentamiento=4)
nota("ciclos", {k: dict(fotogramas=len(next(iter(c.values()))["quat"]) - 1, huesos=sorted(c),
                        con_traslacion=sorted(h for h, v in c.items() if v["loc"] is not None),
                        cierre_max=round(float(max(np.abs(v["quat"][-1] - v["quat"][0]).max() for v in c.values())), 6))
                for k, c in clips.items()})

# 5b. Aleteo: qué frecuencia se lee a cada cadencia (aritmética sobre la amplitud real del ciclo)
C.posar(arm)
p_ala = arm.pose.bones["ala_izq_02"]
ang = np.array([A.angulo_ala(k / 720) for k in range(720)])
lect = dict(amplitud_grados=A.ALETEO["amplitud"], recorrido_grados=round(float(ang.max() - ang.min()), 1),
            ciclo_horneado=dict(fotogramas=A.N_ALETEO, fps=C.FPS, hz=C.FPS / A.N_ALETEO), tabla=[],
            criterio="juicio propio: se lee si hay 6 o más muestras por ciclo; con menos de 2 hay solapamiento (aliasing)")
for fps in (24, 60):
    for hz in (2, 3, 4, 6, 10, 12, 20, 30, 40, 50):
        aparente = abs(hz - round(hz / fps) * fps)
        lect["tabla"].append(dict(fps=fps, hz=hz, muestras_por_ciclo=round(fps / hz, 2),
                                  salto_max_por_fotograma_grados=round(2 * A.ALETEO["amplitud"] * abs(np.sin(np.pi * hz / fps)), 1),
                                  frecuencia_aparente_hz=aparente, se_lee=fps / hz >= 6))
nota("aleteo_lectura", lect)

# 6. Colisiones, fotograma a fotograma
C.posar(arm)


def cruces(a, b):
    return len(a.overlap(b))


def autocruces(arbol, caras):
    cj = [frozenset(c) for c in caras]
    return sum(1 for a, b in arbol.overlap(arbol) if a < b and not (cj[a] & cj[b]))


RAIZ = 0.2      # fracción de envergadura que se considera raíz del ala: va metida en el cuerpo por construcción
SIN_RAIZ = {k: [c for c in M.C[k] if min(G["u_" + k][list(c)]) > RAIZ] for k in ("ala_izq", "ala_der")}


def choque(pose):
    C.posar(arm, pose)
    V = {k: C.evaluadas(o) for k, o in piezas.items()}
    T = {k: C.bvh(V[k], M.C[k]) for k in piezas}
    A_ = {k: C.bvh(V[k], SIN_RAIZ[k]) for k in SIN_RAIZ}
    r = {}
    ui, ud = G["u_ala_izq"], G["u_ala_der"]
    r["ala_cuerpo_pares"] = cruces(A_["ala_izq"], T["cuerpo"]) + cruces(A_["ala_der"], T["cuerpo"])
    r["ala_vertices_dentro_del_cuerpo"] = int(C.dentro(T["cuerpo"], V["ala_izq"][ui > RAIZ]).sum()
                                              + C.dentro(T["cuerpo"], V["ala_der"][ud > RAIZ]).sum())
    r["alas_entre_si_pares"] = cruces(A_["ala_izq"], A_["ala_der"])
    r["alas_entre_si_pares_con_raiz"] = cruces(T["ala_izq"], T["ala_der"])
    r["ala_cola_pares_con_raiz"] = cruces(T["ala_izq"], T["cola"]) + cruces(T["ala_der"], T["cola"])
    # Si las alas se atraviesan del todo ya no se cortan: se cuenta cuántos vértices cambiaron de lado
    # respecto al plano de simetría del pecho (el hueso columna_01, del que cuelgan).
    pb = arm.pose.bones["columna_01"]
    inv = np.array((pb.matrix @ pb.bone.matrix_local.inverted()).inverted())
    lado = lambda P: (P @ inv[:3, :3].T + inv[:3, 3])[:, 1]
    r["alas_vertices_al_otro_lado"] = int((lado(V["ala_izq"][ui > RAIZ]) < 0).sum() + (lado(V["ala_der"][ud > RAIZ]) > 0).sum())
    r["alas_distancia_min"] = round(float(np.abs(C.distancia_firmada(A_["ala_der"], V["ala_izq"][ui > RAIZ])).min()), 5)
    r["ala_cola_pares"] = cruces(A_["ala_izq"], T["cola"]) + cruces(A_["ala_der"], T["cola"])
    r["cola_cuerpo_pares"] = cruces(T["cola"], T["cuerpo"])
    r["cola_vertices_dentro_del_cuerpo"] = int(C.dentro(T["cuerpo"], V["cola"][G["q_cola"] > 0.12]).sum())
    r["cuerpo_autocruces"] = autocruces(T["cuerpo"], M.C["cuerpo"])
    r["cuerpo_pliegues"] = M.pliegues(V["cuerpo"])
    if "ventosas" in piezas:
        r["ventosas_cola_pares"] = cruces(T["ventosas"], T["cola"])
    return r


base = choque(None)
col = dict(reposo_sin_animar=base, ciclos={}, raiz_del_ala=RAIZ,
           nota="pares = pares de caras que se cortan; «dentro» = vértices dentro del cuerpo (paridad de rayos); "
                "las medidas de ala excluyen la raíz (u < raiz_del_ala)")
series = {}
for clip, capas in (("reposo", ("reposo", "aleteo")), ("aleteo", ("aleteo",)), ("avance", ("avance", "aleteo"))):
    Nc = len(next(iter(clips[clip].values()))["quat"]) - 1
    filas = [choque(A.pose_de_clips(clips, {c: f for c in capas})) for f in range(Nc)]
    series[clip] = filas
    res = {}
    for k in base:
        x = np.array([f[k] for f in filas], float)
        if k == "alas_distancia_min":
            res[k] = dict(reposo=base[k], min=float(x.min()), fotograma=int(x.argmin()))
        else:
            res[k] = dict(reposo=base[k], max=int(x.max()), fotograma=int(x.argmax()),
                          fotogramas_sobre_reposo=int((x > base[k]).sum()), de=Nc)
    col["ciclos"][clip] = dict(capas=list(capas), fotogramas=Nc, medidas=res)

# Márgenes: cuánto se puede forzar cada movimiento antes del primer choque (fuera de la raíz del ala).
e = G["ejes"]


def primer_choque(angulos, pose_de, claves):
    for a in angulos:
        r = choque(pose_de(a))
        toca = [k for k in claves if r[k] > base[k]]
        if toca:
            return dict(grados=a, choca=toca, valores={k: r[k] for k in toca})
    return dict(grados=None, probado_hasta=angulos[-1])


alas = lambda a: C.pose_alas(G, a)
tent_ = lambda a: C.pose_tentaculo(G, a)
lat_ = lambda a: C.pose_tentaculo(G, a, True)
col["margenes"] = dict(
    alas_cerrando=primer_choque(list(range(0, -31, -1)), alas, ["alas_entre_si_pares", "alas_vertices_al_otro_lado"]),
    alas_bajando=primer_choque(list(range(100, 181, 5)), alas, ["ala_cuerpo_pares", "ala_cola_pares", "alas_entre_si_pares"]),
    tentaculo_enroscando_por_hueso=primer_choque(list(range(0, -41, -2)), tent_, ["cola_cuerpo_pares", "cuerpo_autocruces", "ventosas_cola_pares"]),
    tentaculo_estirando_por_hueso=primer_choque(list(range(0, 41, 2)), tent_, ["cola_cuerpo_pares", "cuerpo_autocruces", "ventosas_cola_pares"]),
    tentaculo_lateral_por_hueso=primer_choque(list(range(0, 41, 2)), lat_, ["cola_cuerpo_pares", "cuerpo_autocruces", "ventosas_cola_pares"]),
    nota="ángulo del hombro respecto al reposo (alas) o giro igual en los 8 huesos (tentáculo); el primer valor con choque")
col["control"] = dict(pose="alas cerradas 14° y tentáculo estirado 30° por hueso (debe dar más de cero)",
                      **{k: v for k, v in choque(dict(alas(-14), **tent_(30))).items() if k != "alas_distancia_min"})
nota("colisiones", col)
C.posar(arm)

# 7. Acciones, guardado y exportación
A.acciones(G, clips)
datos = dict(nombres=np.array(nom), XA=XA, XB=XB_cerrado, s_cuerpo=G["s_cuerpo"])
for k in piezas:
    datos["Wauto/" + k], datos["Wfin/" + k] = W_auto[k], W_fin[k]
for cn, c in clips.items():
    for h, v in c.items():
        datos["clip/%s/%s/quat" % (cn, h)] = v["quat"]
        if v["loc"] is not None:
            datos["clip/%s/%s/loc" % (cn, h)] = v["loc"]
for cn, filas in series.items():
    for k in base:
        datos["choque/%s/%s" % (cn, k)] = np.array([f[k] for f in filas], float)
np.savez_compressed("%s/rig_%s.npz" % (OUT, NIVEL), **datos)
BLEND = "%s/%s.blend" % (OUT, "rig" if NIVEL == "heroe" else "rig_" + NIVEL)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)


def exportar(ruta, paso, optimizar):
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(piezas.values()) + [arm]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_apply=False,
                              export_skins=True, export_influence_nb=4, export_all_influences=False,
                              export_def_bones=False, export_morph=False,
                              export_animations=True, export_animation_mode="NLA_TRACKS",
                              export_force_sampling=True, export_frame_step=paso,
                              export_optimize_animation_size=optimizar,
                              export_optimize_animation_keep_anim_armature=False,
                              export_anim_slide_to_zero=True)
    return L.resumen(ruta)


VAR = {"denso": (1, False), "optimizado": (1, True), "paso2": (2, True), "paso4": (4, True)}
exp = {}
for clave, (paso, opt) in VAR.items():
    ruta = "%s/variantes/colibri_rig_%s_%s.glb" % (OUT, NIVEL, clave)
    r = exportar(ruta, paso, opt)
    exp[clave] = dict(paso=paso, optimizar=opt, bytes=r["bytes"], bytes_animacion=r["bytes_por_parte"]["animacion"],
                      animaciones={a["nombre"]: dict(canales=a["canales"], claves=a["claves"], bytes=a["bytes"])
                                   for a in r["animaciones"]})
    if clave != "denso":
        exp[clave]["error_frente_a_denso"] = L.error_reduccion(
            "%s/variantes/colibri_rig_%s_denso.glb" % (OUT, NIVEL), ruta)
# Criterio propio: la variante más pequeña cuyo error no pase de 1° de giro ni de 0,001 u de traslación.
TOL_GIRO, TOL_TRAS = 1.0, 0.001
elegida = "denso"
for clave in ("optimizado", "paso2", "paso4"):
    e = exp[clave]["error_frente_a_denso"].values()
    if all(x["giro_max_grados"] <= TOL_GIRO and x["traslacion_max"] <= TOL_TRAS for x in e) and exp[clave]["bytes"] < exp[elegida]["bytes"]:
        elegida = clave
FINAL = "%s/colibri_rig_%s.glb" % (OUT, NIVEL)
res = exportar(FINAL, *VAR[elegida])
nota("exportacion", dict(variantes=exp, elegida=elegida, tolerancia=dict(giro_grados=TOL_GIRO, traslacion=TOL_TRAS),
                         entrada_bytes=os.path.getsize(ENTRADA)))
nota("glb", dict(ruta=FINAL, **res))
if not res["skins"] or res["influencias_max"] > 4 or {a["nombre"] for a in res["animaciones"]} != set(clips):
    raise SystemExit("El GLB final no cumple: skin, 4 influencias o nombres de animación")
R["blend"] = BLEND
R["segundos"] = round(time.time() - t0, 1)
volcar(R, "%s/medidas_rig_%s.json" % (OUT, NIVEL))
print("LISTO rig %s en %.1f s -> %s" % (NIVEL, time.time() - t0, FINAL))
