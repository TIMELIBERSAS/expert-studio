# Rig del colibrí reaplicado a la malla V2: esqueleto + pesos + recorridos libres + tres ciclos + medidas + GLB.
# Uso (dentro de la jaula):
#   blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/05_rig_v2.py -- <glb V2> [nivel]
# Salidas en /work/out/v2/: colibri_v2_rig_<nivel>.glb, rig_v2_<nivel>.blend, rig_v2_<nivel>.npz, medidas_rig_v2_<nivel>.json
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy

import rig_comun as C
import rig_anim as A
import rig_v2 as V2
import glb_leer as L

t0 = time.time()
args = sys.argv[sys.argv.index("--") + 1:]
ENTRADA = args[0]
NIVEL = args[1] if len(args) > 1 else next((k for k in ("heroe", "movil", "lejano") if k in os.path.basename(ENTRADA)), "malla")
OUT = "/work/out/v2"
os.makedirs(OUT, exist_ok=True)
bpy.context.scene.render.fps = C.FPS
R = dict(encargo="ES-0023 V2", blender=bpy.app.version_string, entrada=ENTRADA, nivel=NIVEL, fps=C.FPS,
         config={k: v for k, v in V2.CONFIG.items()})
# Ciclos adaptados a la V2 (ver rig.md, sección V2).
A.AVANCE.update(tentaculo=1.0, onda=0.5, lateral=0.2, flexion=0.15)   # en la V1: 4°/hueso hacia atrás y factores 1
# Batido asimétrico: de -35° (arriba) a +65° (abajo) respecto al reposo, igual en héroe y móvil. Sale del recorrido
# libre más estrecho de los dos niveles (héroe: -45° a +80°), con 10° de margen arriba y 15° abajo. En la V1 era
# de +4° a +104° sobre otro eje. Torsión 10° (en la V1, 20°): con 20° el borde de salida rozaba el lomo.
A.ALETEO.update(medio=15.0, amplitud=50.0, torsion=10.0)
A.REPOSO.update(tentaculo=0.6, lateral=0.2)


def nota(k, v):
    R[k] = v
    print("MEDIDA %s (%.1f s)" % (k, time.time() - t0))


def volcar(R, ruta):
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
piezas, cuenta = C.importar(ENTRADA, normales=True)
nota("piezas", cuenta)
G = V2.analizar(piezas)
arm = G["arm"] = C.crear_esqueleto(G)
nom = G["nombres"]
nota("esqueleto", dict(
    huesos=len(nom), deforman=sum(1 for h in G["huesos"] if h[5]), nombres=nom,
    padres={h[0]: h[3] for h in G["huesos"]},
    largos={n: round(G["ejes"][n]["largo"], 4) for n in nom},
    linea_media=dict(largo=round(G["s_pico"], 4), base_tentaculo=round(G["sT"], 4),
                     nota="puntos de la línea media por fracción del tramo horquilla-pico", puntos=G["linea_tabla"]),
    cabezas={h[0]: [round(float(x), 3) for x in h[1]] for h in G["huesos"]},
    radio_enterrado={k: G["radio_enterrado_" + k] for k in ("ala_izq", "ala_der")},
    horquilla=G["horquilla"], pivotes=G["pivotes"], eje_aleteo=list(V2.CONFIG["eje_aleteo"]),
    manguito={k: dict(vertices=int(len(G["m_" + k])), con_peso_del_cuerpo=int((G["m_" + k] > 0).sum()),
                      del_todo_con_el_cuerpo=int((G["m_" + k] >= 0.999).sum()), dentro_del_cuerpo=int(G["dentro_" + k].sum()))
              for k in ("ala_izq", "ala_der")}))

# 2. Pesos automáticos
C.pesos_automaticos(arm, piezas)
W_auto = {k: C.leer_pesos(o, nom) for k, o in piezas.items()}
propios = dict(cuerpo=["columna", "cuello", "cabeza", "tentaculo", "cola"], ala_izq=["ala_izq"], ala_der=["ala_der"])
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
ZONA_CUELLO = G["piel"] & ~G["es_cola"] & (G["s_cuerpo"] > G["sM"])
PRUEBAS = C.poses_de_prueba(G)
PRUEBAS["alas_abajo"] = C.pose_alas(G, 80)          # límite del recorrido libre que midió modelado
PRUEBAS["alas_abajo_100"] = C.pose_alas(G, 100)     # el mismo ángulo que se midió en la V1
PRUEBAS["alas_arriba"] = C.pose_alas(G, -40)


CARAS_PIEL = [c for c in M.C["cuerpo"] if G["piel"][list(c)].all()]
IV = np.concatenate(G["conchas"]) if G["conchas"] else np.zeros(0, int)
D0_VENTOSAS = np.abs(C.distancia_firmada(C.bvh(M.V0["cuerpo"], CARAS_PIEL), M.V0["cuerpo"][IV])) if len(IV) else None


def ventosas(Vc):
    """Cuánto cambia la distancia de los aros de ventosa a la piel respecto al reposo (los aros van rígidos)."""
    if not len(IV):
        return None
    d = np.abs(C.distancia_firmada(C.bvh(Vc, CARAS_PIEL), Vc[IV]))
    dd = np.abs(d - D0_VENTOSAS)
    return dict(cambio_distancia_a_la_piel_max=round(float(dd.max()), 5), cambio_p99=round(float(np.percentile(dd, 99)), 5),
                vertices=int(len(IV)), aros=len(G["conchas"]))


def medir(pose):
    r, V = M.medir(pose)
    r["ventosas"] = ventosas(V["cuerpo"])
    r["cola"] = M.estiramiento("cuerpo", V["cuerpo"], G["es_cola"])
    r["cuello_y_cabeza"] = M.estiramiento("cuerpo", V["cuerpo"], ZONA_CUELLO)
    r["manguito_izq"] = M.estiramiento("ala_izq", V["ala_izq"], G["m_ala_izq"] > 0)
    return r


nota("deformacion_automaticos", {p: medir(pose) for p, pose in PRUEBAS.items()})

# 3. Pesos por código
W_fin = V2.pesos(G, piezas, W_auto)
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
nota("deformacion_corregidos", {p: medir(pose) for p, pose in PRUEBAS.items()})

# 4. Choques. «Ala libre» = caras del ala sin ningún peso del cuerpo (el manguito va bajo la piel a propósito).
CJ = [frozenset(c) for c in CARAS_PIEL]          # los autocruces se cuentan solo en la piel, sin los aros de ventosa
LIBRE = {k: [c for c in M.C[k] if max(G["m_" + k][list(c)]) == 0] for k in ("ala_izq", "ala_der")}
VLIBRE = {k: G["m_" + k] == 0 for k in LIBRE}
ULT = {}                         # vértices evaluados de la última pose medida


def choque(pose, partes=("alas", "cuerpo")):
    C.posar(arm, pose)
    V = {k: C.evaluadas(o) for k, o in piezas.items()}
    ULT.update(V)
    Tc = C.bvh(V["cuerpo"], M.C["cuerpo"])
    r = {}
    if "alas" in partes:
        A_ = {k: C.bvh(V[k], LIBRE[k]) for k in LIBRE}
        r["ala_cuerpo_pares"] = len(A_["ala_izq"].overlap(Tc)) + len(A_["ala_der"].overlap(Tc))
        r["ala_vertices_dentro_del_cuerpo"] = int(sum(C.dentro(Tc, V[k][VLIBRE[k]]).sum() for k in LIBRE))
        r["alas_entre_si_pares"] = len(A_["ala_izq"].overlap(A_["ala_der"]))
        r["alas_vertices_al_otro_lado"] = int((V["ala_izq"][VLIBRE["ala_izq"]][:, 1] < 0).sum()
                                              + (V["ala_der"][VLIBRE["ala_der"]][:, 1] > 0).sum())
    if "cuerpo" in partes:
        Tp = C.bvh(V["cuerpo"], CARAS_PIEL)
        r["cuerpo_autocruces"] = sum(1 for a, b in Tp.overlap(Tp) if a < b and not (CJ[a] & CJ[b]))
        r["cuerpo_pliegues"] = M.pliegues(V["cuerpo"])
    return r


base = choque(None)
nota("choques_en_reposo", dict(base, nota="autocruces solo de la piel (sin aros de ventosa); lo que haya en reposo "
                                          "se descuenta como línea de base", caras_de_ala_libre={k: len(v) for k, v in LIBRE.items()},
                               caras_de_ala={k: len(M.C[k]) for k in LIBRE}))


def toca(r):
    return {k: v for k, v in r.items() if k != "alas_vertices_al_otro_lado" and v > base[k]}


def libre(serie):
    """Tramo sin choques alrededor de 0 en una serie {ángulo: choques}."""
    ang = sorted(serie)
    lo = hi = 0
    for a in [x for x in ang if x > 0]:
        if serie[a]:
            break
        hi = a
    for a in [x for x in reversed(ang) if x < 0]:
        if serie[a]:
            break
        lo = a
    return [lo, hi]


# 5. Recorridos libres con huesos y pesos reales
punta = arm.pose.bones["ala_izq_02"]
C.posar(arm)
z0 = punta.tail.z
rec = dict(nota="ángulos respecto al reposo. Alas: giro del hombro sobre el eje del pivote, positivo baja. Tentáculo: el mismo "
                "giro en cada uno de los 8 huesos; «perfil» positivo lo lleva hacia atrás, «lateral» sobre el eje h de cada hueso")
s_alas, z_punta = {}, {}
for a in range(-90, 125, 5):
    s_alas[a] = toca(choque(C.pose_alas(G, a), ("alas",)))
    z_punta[a] = round(float(punta.tail.z - z0), 4)
rec["alas"] = dict(libre=libre(s_alas), choques={str(a): v for a, v in s_alas.items() if v},
                   punta_del_ala_sube={str(a): z_punta[a] for a in (-40, 0, 40, 80)})
s_perf = {a: toca(choque(C.pose_tentaculo(G, a), ("cuerpo",))) for a in range(-14, 15)}
s_lat = {a: toca(choque(C.pose_tentaculo(G, a, True), ("cuerpo",))) for a in range(-14, 15, 2)}
rec["tentaculo_perfil_por_hueso"] = dict(libre=libre(s_perf), choques={str(a): v for a, v in s_perf.items() if v})
rec["tentaculo_lateral_por_hueso"] = dict(libre=libre(s_lat), choques={str(a): v for a, v in s_lat.items() if v})
rec["modelado_ES0019"] = dict(alas=[-40, 80], tentaculo_curva_total=[-40, 30],
                              nota="medido por modelado con pesos de prueba, sin huesos (presupuestos-v2.md, tabla 6)")
nota("recorridos", rec)

# 6. Ciclos: se anota cuánto margen deja el batido fijado arriba respecto al recorrido libre medido en este nivel
lo, hi = rec["alas"]["libre"]
clips = A.construir_clips(G, calentamiento=4)
ang = np.array([A.angulo_ala(k / 720) for k in range(720)])
nota("ciclos", dict(
    aleteo=dict(A.ALETEO, hombro_min=round(float(ang.min()), 1), hombro_max=round(float(ang.max()), 1),
                recorrido_grados=round(float(ang.max() - ang.min()), 1),
                margen_arriba_y_abajo=[round(float(ang.min() - lo), 1), round(float(hi - ang.max()), 1)],
                fotogramas=A.N_ALETEO, hz=C.FPS / A.N_ALETEO),
    avance=dict(A.AVANCE), retardo=A.RETARDO,
    clips={k: dict(fotogramas=len(next(iter(c.values()))["quat"]) - 1, huesos=sorted(c),
                   con_traslacion=sorted(h for h, v in c.items() if v["loc"] is not None),
                   cierre_max=round(float(max(np.abs(v["quat"][-1] - v["quat"][0]).max() for v in c.values())), 6))
           for k, c in clips.items()}))

# 7. Colisiones, fotograma a fotograma
col = dict(ciclos={})
series = {}
for clip, capas in (("reposo", ("reposo", "aleteo")), ("aleteo", ("aleteo",)), ("avance", ("avance", "aleteo"))):
    Nc = len(next(iter(clips[clip].values()))["quat"]) - 1
    filas, est = [], {}
    for f in range(Nc):
        filas.append(choque(A.pose_de_clips(clips, {c: f for c in capas}), ("alas",) if clip == "aleteo" else ("alas", "cuerpo")))
        for zona, e in (("cuerpo", M.estiramiento("cuerpo", ULT["cuerpo"])),
                        ("cuello_y_cabeza", M.estiramiento("cuerpo", ULT["cuerpo"], ZONA_CUELLO)),
                        ("base_tentaculo", M.estiramiento("cuerpo", ULT["cuerpo"], M.zona_base)),
                        ("cola", M.estiramiento("cuerpo", ULT["cuerpo"], G["es_cola"])),
                        ("tentaculo", M.estiramiento("cuerpo", ULT["cuerpo"], G["piel"] & ~G["es_cola"] & (G["s_cuerpo"] < G["sT"]))),
                        ("ala_izq", M.estiramiento("ala_izq", ULT["ala_izq"])),
                        ("manguito_izq", M.estiramiento("ala_izq", ULT["ala_izq"], G["m_ala_izq"] > 0))):
            z = est.setdefault(zona, dict(min=9.0, max=0.0, fuera_de_25pct_max=0, aristas=e["aristas"]))
            z.update(min=min(z["min"], e["min"]), max=max(z["max"], e["max"]),
                     fuera_de_25pct_max=max(z["fuera_de_25pct_max"], e["fuera_de_25pct"]))
        e = M.estiramiento("cuerpo", ULT["cuerpo"])
        if e["fuera_de_25pct"] > est["cuerpo"].get("peor", (-1,))[0]:
            # dónde caen las aristas del cuerpo que cambian más de un 25 % en el peor fotograma
            E, L0 = M.E["cuerpo"], M.L0["cuerpo"]
            rr = np.linalg.norm(ULT["cuerpo"][E[:, 0]] - ULT["cuerpo"][E[:, 1]], axis=1) / np.maximum(L0, 1e-12)
            mal = ((rr < 0.75) | (rr > 1.25)) & (L0 > 1e-9)
            mid = (M.V0["cuerpo"][E[mal, 0]] + M.V0["cuerpo"][E[mal, 1]]) / 2
            est["cuerpo"]["peor"] = (e["fuera_de_25pct"], f)
            est["cuerpo"]["peor_fotograma"] = dict(
                fotograma=f, aristas=int(mal.sum()), en_aros_de_ventosa=int((~G["piel"][E[mal, 0]]).sum()),
                en_la_cola=int(G["es_cola"][E[mal, 0]].sum()), largo_reposo_max=round(float(L0[mal].max()), 5) if mal.any() else 0,
                caja_en_reposo=[mid.min(0).round(3).tolist(), mid.max(0).round(3).tolist()] if mal.any() else None)
    est["cuerpo"].pop("peor", None)
    series[clip] = filas
    col.setdefault("estiramiento_en_ciclos", {})[clip] = est
    res = {}
    for k in filas[0]:
        x = np.array([f[k] for f in filas], float)
        res[k] = dict(reposo=base[k], max=int(x.max()), fotograma=int(x.argmax()),
                      fotogramas_sobre_reposo=int((x > base[k]).sum()), de=Nc)
    col["ciclos"][clip] = dict(capas=list(capas), fotogramas=Nc, medidas=res)
col["control"] = dict(pose="alas subidas 70° y tentáculo 14° por hueso hacia atrás (debe dar más que el reposo)",
                      **choque(dict(C.pose_alas(G, -70), **C.pose_tentaculo(G, 14))))
nota("colisiones", col)
C.posar(arm)

# 8. Acciones, guardado y exportación
A.acciones(G, clips)
datos = dict(nombres=np.array(nom), s_cuerpo=G["s_cuerpo"], es_cola=G["es_cola"], q_cola=G["q_cola"],
             m_ala_izq=G["m_ala_izq"], m_ala_der=G["m_ala_der"])
for k in piezas:
    datos["Wauto/" + k], datos["Wfin/" + k] = W_auto[k], W_fin[k]
for cn, c in clips.items():
    for h, v in c.items():
        datos["clip/%s/%s/quat" % (cn, h)] = v["quat"]
        if v["loc"] is not None:
            datos["clip/%s/%s/loc" % (cn, h)] = v["loc"]
np.savez_compressed("%s/rig_v2_%s.npz" % (OUT, NIVEL), **datos)
BLEND = "%s/rig_v2_%s.blend" % (OUT, NIVEL)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)

FINAL = "%s/colibri_v2_rig_%s.glb" % (OUT, NIVEL)
bpy.ops.object.select_all(action="DESELECT")
for o in list(piezas.values()) + [arm]:
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.gltf(filepath=FINAL, export_format="GLB", use_selection=True, export_apply=False,
                          export_skins=True, export_influence_nb=4, export_all_influences=False,
                          export_def_bones=False, export_morph=False,
                          export_animations=True, export_animation_mode="NLA_TRACKS",
                          export_force_sampling=True, export_frame_step=1,
                          export_optimize_animation_size=False,
                          export_optimize_animation_keep_anim_armature=False,
                          export_anim_slide_to_zero=True)
res = L.resumen(FINAL)
j, _ = L.abrir(FINAL)[:2]
res["atributos_por_primitiva"] = [sorted(p["attributes"]) for m in j["meshes"] for p in m["primitives"]]
res["materiales_nombres"] = [m.get("name") for m in j.get("materials", [])]
res["nodos_malla"] = [n.get("name") for n in j["nodes"] if "mesh" in n]
nota("glb", dict(ruta=FINAL, entrada_bytes=os.path.getsize(ENTRADA), **res))
if not res["skins"] or res["influencias_max"] > 4 or {a["nombre"] for a in res["animaciones"]} != set(clips):
    raise SystemExit("El GLB final no cumple: skin, 4 influencias o nombres de animación")
R["blend"] = BLEND
R["segundos"] = round(time.time() - t0, 1)
volcar(R, "%s/medidas_rig_v2_%s.json" % (OUT, NIVEL))
print("LISTO rig V2 %s en %.1f s -> %s" % (NIVEL, time.time() - t0, FINAL))
