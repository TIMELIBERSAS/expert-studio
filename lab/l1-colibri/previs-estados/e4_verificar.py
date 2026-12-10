"""ES-0022 · Verifica estados.glb contra camaras-estados.json.

    blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/previs/e4_verificar.py

A. Lee el GLB como archivo (sin Blender): cámaras, animaciones, piel, marcadores; y compara la cámara
   animada del GLB, en cada fotograma clave, con la posición, la dirección y la lente del JSON.
B. Reimporta el GLB en una escena vacía y mide la caja del colibrí en pantalla en cada fotograma clave:
   debe coincidir con la medida al construir y cumplir lo previsto (centro, alto y margen).
C. Con las medidas del JSON, comprueba todos los fotogramas de cada estado.
Escribe /work/out/verificacion-estados.json y sale con error si algo falla.
"""
import json
import math
import os
import struct
import sys

import bpy
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import estados_comun as C  # noqa: E402

SALIDA = "/work/out"
GLB = os.path.join(SALIDA, "estados.glb")
TOL_POS, TOL_DIR, TOL_LENTE, TOL_CAJA = 0.002, 0.02, 0.01, 0.01     # m, grados, grados, fracción de pantalla
RESULTADOS = []


def anotar(seccion, nombre, bien, detalle):
    RESULTADOS.append(dict(seccion=seccion, comprobacion=nombre, bien=bool(bien), detalle=detalle))
    print("%s %s · %s · %s" % ("BIEN " if bien else "FALLO", seccion, nombre, detalle))


# ---------- A. el archivo ----------

def leer_glb(ruta):
    with open(ruta, "rb") as fh:
        dat = fh.read()
    magia, version, largo = struct.unpack_from("<4sII", dat, 0)
    n, tipo = struct.unpack_from("<I4s", dat, 12)
    doc = json.loads(dat[20:20 + n].decode("utf-8"))
    m, tipo2 = struct.unpack_from("<I4s", dat, 20 + n)
    return magia, version, largo == len(dat), doc, dat[28 + n:28 + n + m]


def accesor(doc, binario, i):
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    ancho = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    if a["componentType"] != 5126:
        raise RuntimeError("accesor %d no es float" % i)
    ini = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    return np.frombuffer(binario, dtype="<f4", count=a["count"] * ancho, offset=ini).reshape(a["count"], ancho).astype(float)


def canales(doc, binario):
    """(nodo, propiedad) -> (tiempos, valores), reuniendo todas las animaciones."""
    out = {}
    for an in doc.get("animations", []):
        for ch in an["channels"]:
            s = an["samplers"][ch["sampler"]]
            out[(ch["target"]["node"], ch["target"]["path"])] = (
                accesor(doc, binario, s["input"])[:, 0], accesor(doc, binario, s["output"]), s.get("interpolation", "LINEAR"))
    return out


def muestra(canal, t):
    ts, vs, _ = canal
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = int(np.searchsorted(ts, t, side="right") - 1)
    k = (t - ts[i]) / (ts[i + 1] - ts[i])
    a, b = vs[i], vs[i + 1]
    if len(a) == 4 and np.dot(a, b) < 0:
        b = -b
    v = a + (b - a) * k
    return v / np.linalg.norm(v) if len(a) == 4 else v


def matriz(t, r, s):
    x, y, z, w = r
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4)
    M[:3, :3] = R * np.asarray(s)[None, :]
    M[:3, 3] = t
    return M


def mundo(doc, can, padres, i, t):
    M = np.eye(4)
    while i is not None:
        n = doc["nodes"][i]
        tr = muestra(can[(i, "translation")], t) if (i, "translation") in can else n.get("translation", [0, 0, 0])
        ro = muestra(can[(i, "rotation")], t) if (i, "rotation") in can else n.get("rotation", [0, 0, 0, 1])
        es = muestra(can[(i, "scale")], t) if (i, "scale") in can else n.get("scale", [1, 1, 1])
        M = matriz(tr, ro, es) @ M
        i = padres.get(i)
    return M


def a_gltf(p):
    return np.array([p[0], p[2], -p[1]])


def seccion_a(datos):
    magia, version, largo_bien, doc, binario = leer_glb(GLB)
    anotar("A", "cabecera", magia == b"glTF" and version == 2 and largo_bien, "glTF %d, %d bytes" % (version, os.path.getsize(GLB)))
    nodos = doc["nodes"]
    por_nombre = {n.get("name"): i for i, n in enumerate(nodos)}
    padres = {h: i for i, n in enumerate(nodos) for h in n.get("children", [])}
    cams = doc.get("cameras", [])
    anotar("A", "cámaras", len(cams) == 2 and all(c["type"] == "perspective" for c in cams),
           "%d cámaras: %s" % (len(cams), [c.get("name") for c in cams]))
    for fm, inf in datos["formatos"].items():
        cam = next((c for c in cams if c.get("name") == inf["camara"]), None)
        p = cam["perspective"] if cam else {}
        quiere_v = inf["claves"][0]["campo_vertical_grados"]
        bien = (cam is not None and abs(p.get("aspectRatio", 0) - C.FORMATOS[fm]["aspecto"]) < 1e-6
                and abs(math.degrees(p.get("yfov", 0)) - quiere_v) < TOL_LENTE)
        anotar("A", "proporción y campo de %s" % inf["camara"], bien,
               "aspectRatio %.4f (previsto %.4f); yfov %.4f° (fotograma 0: %.4f°)"
               % (p.get("aspectRatio", 0), C.FORMATOS[fm]["aspecto"], math.degrees(p.get("yfov", 0)), quiere_v))
    anims = doc.get("animations", [])
    can = canales(doc, binario)
    anotar("A", "animaciones", len(anims) >= 1,
           "%d animación(es): %s" % (len(anims), ["%s (%d canales)" % (a.get("name"), len(a["channels"])) for a in anims]))
    animados = {nodos[i].get("name") for i, _ in can}
    piden = {"colibri_raiz", "colibri_ala_izq", "colibri_ala_der", "colibri_cola", "cabeza", "CAM_estados_H",
             "CAM_estados_V", "LENTE_H", "LENTE_V"} | {"tent_%02d" % k for k in range(C.N_TENT)}
    anotar("A", "nodos animados", piden <= animados, "faltan: %s" % sorted(piden - animados) if piden - animados
           else "%d nodos con canal, incluidos los %d pedidos" % (len(animados), len(piden)))
    ts = can[(por_nombre["colibri_raiz"], "translation")][0]
    anotar("A", "duración y muestreo", abs(ts[-1] - C.F_FIN / C.FPS) < 1e-3 and len(ts) == C.F_FIN + 1,
           "%d muestras, de %.4f a %.4f s" % (len(ts), ts[0], ts[-1]))
    pieles = doc.get("skins", [])
    con_piel = sorted(n.get("name") for n in nodos if "skin" in n)
    anotar("A", "piel", len(pieles) == 1 and len(pieles[0]["joints"]) == 2 + C.N_TENT
           and con_piel == ["colibri_cuerpo", "colibri_ventosas"],
           "%d piel(es), %s huesos, mallas: %s" % (len(pieles), [len(p["joints"]) for p in pieles], con_piel))
    marcas = {n["name"]: n.get("extras", {}).get("fotograma") for n in nodos if n.get("name", "").startswith("MARCA_")}
    espera = {m["nombre"]: m["fotograma"] for m in datos["marcadores"]}
    anotar("A", "marcadores", marcas == espera, "%d marcadores con su fotograma en extras" % len(marcas))

    peor = dict(pos=0.0, dir=0.0, lente=0.0)
    for fm, inf in datos["formatos"].items():
        suf = C.FORMATOS[fm]["sufijo"]
        i_cam = next(i for i, n in enumerate(nodos) if "camera" in n and (n.get("name", "").startswith("CAM_estados_" + suf)
                     or nodos[padres.get(i, i)].get("name", "") == "CAM_estados_" + suf))
        for k in inf["claves"]:
            t = k["fotograma"] / C.FPS
            M = mundo(doc, can, padres, i_cam, t)
            pos, frente = M[:3, 3], -M[:3, 2] / np.linalg.norm(M[:3, 2])
            quiere = a_gltf(np.array(k["objetivo"]) - np.array(k["posicion"]))
            quiere = quiere / np.linalg.norm(quiere)
            peor["pos"] = max(peor["pos"], float(np.linalg.norm(pos - a_gltf(k["posicion"]))))
            peor["dir"] = max(peor["dir"], math.degrees(math.acos(min(1.0, float(frente @ quiere)))))
            lente = muestra(can[(por_nombre["LENTE_" + suf], "translation")], t)[0]
            peor["lente"] = max(peor["lente"], abs(float(lente) - k["campo_vertical_grados"]))
    anotar("A", "cámara del GLB en los fotogramas clave", peor["pos"] <= TOL_POS and peor["dir"] <= TOL_DIR and peor["lente"] <= TOL_LENTE,
           "peor desvío: posición %.4f m (tol %.3f), dirección %.4f° (tol %.2f), lente %.4f° (tol %.2f)"
           % (peor["pos"], TOL_POS, peor["dir"], TOL_DIR, peor["lente"], TOL_LENTE))
    return dict(peor_camara=peor, animaciones=[dict(nombre=a.get("name"), canales=len(a["channels"])) for a in anims],
                nodos=len(nodos), mallas=len(doc.get("meshes", [])), bytes=os.path.getsize(GLB))


# ---------- B. reimportado ----------

def caja(dg, mallas, cam, campo_v, aspecto):
    inv = np.array(cam.evaluated_get(dg).matrix_world.inverted())
    tv = math.tan(campo_v / 2)
    th = tv * aspecto
    xs, ys = [], []
    for ob in mallas:
        ev = ob.evaluated_get(dg)
        n = len(ev.data.vertices)
        co = np.empty(n * 3)
        ev.data.vertices.foreach_get("co", co)
        q = (np.c_[co.reshape(n, 3), np.ones(n)] @ np.array(ev.matrix_world).T) @ inv.T
        xs.append(q[:, 0] / (-q[:, 2] * th))
        ys.append(q[:, 1] / (-q[:, 2] * tv))
    x, y = np.concatenate(xs), np.concatenate(ys)
    return dict(xmin=float(x.min()), xmax=float(x.max()), ymin=float(y.min()), ymax=float(y.max()))


def seccion_b(datos):
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    esc = bpy.context.scene
    esc.render.fps, esc.render.fps_base = C.FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=GLB)
    mallas = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("colibri_")]
    raiz = bpy.data.objects["colibri_raiz"]
    anotar("B", "reimportación", len(mallas) == 5, "mallas del colibrí: %s" % sorted(o.name for o in mallas))
    filas = []
    for fm, inf in datos["formatos"].items():
        suf, aspecto = C.FORMATOS[fm]["sufijo"], C.FORMATOS[fm]["aspecto"]
        cam = next(o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("CAM_estados_" + suf))
        for k in inf["claves"]:
            esc.frame_set(k["fotograma"])
            dg = bpy.context.evaluated_depsgraph_get()
            cv = math.radians(k["campo_vertical_grados"])
            cj = caja(dg, mallas, cam, cv, aspecto)
            dif = max(abs(cj[a] - k["caja_medida"][a]) for a in cj)
            alto = (cj["ymax"] - cj["ymin"]) / 2
            q = np.array(cam.evaluated_get(dg).matrix_world.inverted()) @ np.r_[np.array(raiz.evaluated_get(dg).matrix_world.translation), 1.0]
            cx, cy = q[0] / (-q[2] * math.tan(cv / 2) * aspecto), q[1] / (-q[2] * math.tan(cv / 2))
            desvio = max(abs(cx - k["previsto"]["sx"]), abs(cy - k["previsto"]["sy"]))
            borde = max(abs(v) for v in cj.values())
            lo, hi = k["previsto"]["alto"]
            area = (cj["ymax"] - cj["ymin"]) * (cj["xmax"] - cj["xmin"]) / 4
            bien = dif <= TOL_CAJA and desvio <= C.TOL_CENTRO and lo <= alto <= hi and borde <= C.MARGEN
            if k["estado"] == "E3":
                anotar("B", "%s E3 %s (f %d): tamaño" % (fm, k["momento"], k["fotograma"]), area >= C.AREA_MIN_E3,
                       "la caja del colibrí ocupa %.1f %% del encuadre (mínimo %.0f %%)" % (100 * area, 100 * C.AREA_MIN_E3))
            filas.append(dict(formato=fm, estado=k["estado"], momento=k["momento"], fotograma=k["fotograma"],
                              caja={a: round(b, 4) for a, b in cj.items()}, alto=round(alto, 4), area=round(area, 4),
                              ancho=round((cj["xmax"] - cj["xmin"]) / 2, 4), centro=[round(float(cx), 4), round(float(cy), 4)],
                              desvio_centro=round(float(desvio), 4), diferencia_con_construccion=round(dif, 5),
                              borde=round(borde, 4), bien=bool(bien)))
            anotar("B", "%s %s %s (f %d)" % (fm, k["estado"], k["momento"], k["fotograma"]), bien,
                   "centro (%.3f, %.3f) previsto (%.2f, %.2f); alto %.3f previsto %.2f-%.2f; borde %.3f; dif. con la construcción %.4f"
                   % (cx, cy, k["previsto"]["sx"], k["previsto"]["sy"], alto, lo, hi, borde, dif))
    return filas


# ---------- C. todos los fotogramas ----------

def seccion_c(datos):
    for fm, inf in datos["formatos"].items():
        for est, d in inf["por_estado"].items():
            lo, hi = C.ALTO_PREVISTO[fm][est]
            bien = d["borde_max"] <= C.MARGEN and lo <= d["alto_min"] and d["alto_max"] <= hi
            anotar("C", "%s %s, fotogramas %d-%d" % (fm, est, d["fotogramas"][0], d["fotogramas"][1]), bien,
                   "alto %.3f-%.3f (previsto %.2f-%.2f); borde máximo %.3f en f %d (margen %.2f)"
                   % (d["alto_min"], d["alto_max"], lo, hi, d["borde_max"], d["fotograma_borde_max"], C.MARGEN))
        v = inf["viaje_E3"]
        anotar("C", "%s E3: la cámara viaja" % fm, v["recorrido_camara_E3_m"] >= 0.8 * v["recorrido_colibri_E3_m"],
               "cámara %.2f m, colibrí %.2f m; distancia entre ambos %.1f-%.1f m; acimut %.0f° a %.0f°"
               % (v["recorrido_camara_E3_m"], v["recorrido_colibri_E3_m"], v["distancia_al_colibri_E3_m"][0],
                  v["distancia_al_colibri_E3_m"][1], v["acimut_E3_grados"][0], v["acimut_E3_grados"][1]))
        anotar("C", "%s: el mundo 2 asoma antes del final y acaba entero" % fm,
               v["mundo2_primer_fotograma_en_cuadro"] is not None
               and v["mundo2_primer_fotograma_en_cuadro"] <= C.MUNDO2_ASOMA_ANTES_DE and v["mundo2_entero_al_final"],
               "asoma en f %s, entero desde f %s; caja final %s"
               % (v["mundo2_primer_fotograma_en_cuadro"], v["mundo2_primer_fotograma_entero"], v["mundo2_caja_final"]))
        ct = v["mundo2_fotogramas_cortado"]
        anotar("C", "%s: el mundo 2 nunca queda cortado en E3" % fm, not v["mundo2_fotogramas_cortado_en_E3"],
               "cortado por un borde en %d fotogramas%s; en E3: %s"
               % (len(ct), " (f %d a f %d)" % (ct[0], ct[-1]) if ct else "", v["mundo2_fotogramas_cortado_en_E3"]))


def principal():
    with open(os.path.join(SALIDA, "camaras-estados.json"), encoding="utf-8") as fh:
        datos = json.load(fh)
    resumen = seccion_a(datos)
    filas = seccion_b(datos)
    seccion_c(datos)
    fallos = [r for r in RESULTADOS if not r["bien"]]
    with open(os.path.join(SALIDA, "verificacion-estados.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(id="ES-0022", glb=resumen, tolerancias=dict(posicion_m=TOL_POS, direccion_grados=TOL_DIR,
                       lente_grados=TOL_LENTE, caja=TOL_CAJA, centro=C.TOL_CENTRO, margen=C.MARGEN),
                       comprobaciones=RESULTADOS, fotogramas_clave=filas,
                       bien=len(RESULTADOS) - len(fallos), fallos=len(fallos)), fh, ensure_ascii=False, indent=1)
    print("VERIFICACIÓN: %d bien, %d fallos" % (len(RESULTADOS) - len(fallos), len(fallos)))
    if fallos:
        raise RuntimeError("%d comprobaciones fallan" % len(fallos))


principal()
