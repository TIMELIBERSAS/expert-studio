# Lectura directa de un GLB (JSON + binario), sin Blender: skin, influencias, animaciones y tamaños.
import json
import struct

import numpy as np

NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
TIPO = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def abrir(ruta):
    with open(ruta, "rb") as f:
        b = f.read()
    magia, _, total = struct.unpack("<4sII", b[:12])
    if magia != b"glTF" or total != len(b):
        raise ValueError("no es un GLB íntegro: " + ruta)
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    o = 20 + n
    m = struct.unpack("<I", b[o:o + 4])[0] if o < len(b) else 0
    return j, b[o + 8:o + 8 + m], len(b), n


def accesor(j, bn, i):
    a = j["accessors"][i]
    bv = j["bufferViews"][a["bufferView"]]
    dt = np.dtype(TIPO[a["componentType"]])
    n = NCOMP[a["type"]]
    paso = bv.get("byteStride", dt.itemsize * n)
    if paso != dt.itemsize * n:
        raise ValueError("accesor intercalado: no previsto")
    o = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    x = np.frombuffer(bn, dtype=dt, count=a["count"] * n, offset=o).reshape(a["count"], n)
    if a.get("normalized") and dt.kind in "ui":
        x = x / float(np.iinfo(dt).max)
    return x


def bytes_accesor(j, i):
    a = j["accessors"][i]
    return a["count"] * NCOMP[a["type"]] * np.dtype(TIPO[a["componentType"]]).itemsize


def resumen(ruta):
    j, bn, total, njson = abrir(ruta)
    nodos = j.get("nodes", [])
    r = dict(bytes=total, bytes_json=njson, bytes_binario=len(bn), nodos=len(nodos),
             mallas=len(j.get("meshes", [])), materiales=len(j.get("materials", [])),
             extensiones=j.get("extensionsUsed", []), skins=[], primitivas=[], animaciones=[])
    for s in j.get("skins", []):
        r["skins"].append(dict(nombre=s.get("name"), huesos=len(s["joints"]),
                               nombres=[nodos[i].get("name") for i in s["joints"]],
                               matrices_inversas="inverseBindMatrices" in s))
    con_skin = {n["mesh"]: n.get("skin") for n in nodos if "mesh" in n}
    usados_malla, usados_piel = set(), set()
    tri = vert = 0
    hist = np.zeros(9, dtype=int)
    for mi, m in enumerate(j.get("meshes", [])):
        for p in m["primitives"]:
            at = p["attributes"]
            d = dict(malla=m.get("name"), skin=con_skin.get(mi), atributos=sorted(at),
                     vertices=j["accessors"][at["POSITION"]]["count"],
                     triangulos=j["accessors"][p["indices"]]["count"] // 3)
            tri += d["triangulos"]
            vert += d["vertices"]
            for k, v in at.items():
                (usados_piel if k.startswith(("JOINTS", "WEIGHTS")) else usados_malla).add(v)
            usados_malla.add(p["indices"])
            juegos = sorted(k for k in at if k.startswith("WEIGHTS_"))
            if juegos:
                W = np.hstack([accesor(j, bn, at[k]) for k in juegos]).astype(float)
                J = np.hstack([accesor(j, bn, at[k.replace("WEIGHTS", "JOINTS")]) for k in juegos])
                nz = (W > 0).sum(1)
                hist += np.bincount(nz, minlength=9)[:9]
                d.update(juegos_de_pesos=len(juegos), influencias_max=int(nz.max()),
                         vertices_sin_peso=int((nz == 0).sum()),
                         suma_min=round(float(W.sum(1).min()), 5), suma_max=round(float(W.sum(1).max()), 5),
                         huesos_usados=int(len(np.unique(J[W > 0]))),
                         tipo_pesos=str(TIPO[j["accessors"][at[juegos[0]]]["componentType"]].__name__),
                         tipo_huesos=str(TIPO[j["accessors"][at["JOINTS_0"]]["componentType"]].__name__))
            r["primitivas"].append(d)
    r["triangulos"], r["vertices_gpu"] = tri, vert
    r["influencias_histograma"] = {str(k): int(v) for k, v in enumerate(hist) if v}
    r["influencias_max"] = max([p.get("influencias_max", 0) for p in r["primitivas"]] or [0])
    usados_anim = set()
    for a in j.get("animations", []):
        porruta, claves, entradas = {}, 0, set()
        tmax, cuentas = 0.0, []
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            porruta[c["target"]["path"]] = porruta.get(c["target"]["path"], 0) + 1
            n = j["accessors"][s["input"]]["count"]
            claves += n
            cuentas.append(n)
            entradas.add(s["input"])
            usados_anim.update((s["input"], s["output"]))
            tmax = max(tmax, float(j["accessors"][s["input"]]["max"][0]))
        mis = set()
        for s in a["samplers"]:
            mis.update((s["input"], s["output"]))
        r["animaciones"].append(dict(
            nombre=a.get("name"), canales=len(a["channels"]), por_ruta=porruta, claves=claves,
            claves_por_canal_min=min(cuentas), claves_por_canal_max=max(cuentas), duracion_s=round(tmax, 4),
            huesos=sorted({nodos[c["target"]["node"]].get("name") for c in a["channels"]}),
            interpolacion=sorted({s.get("interpolation", "LINEAR") for s in a["samplers"]}),
            bytes=sum(bytes_accesor(j, i) for i in mis)))
    ibm = {s["inverseBindMatrices"] for s in j.get("skins", []) if "inverseBindMatrices" in s}
    r["bytes_por_parte"] = dict(malla=sum(bytes_accesor(j, i) for i in usados_malla),
                                pesos_y_huesos=sum(bytes_accesor(j, i) for i in usados_piel),
                                matrices_inversas=sum(bytes_accesor(j, i) for i in ibm),
                                animacion=sum(bytes_accesor(j, i) for i in usados_anim))
    return r


def canales(ruta):
    """{animación: {(hueso, ruta): (tiempos, valores)}} y la pose de reposo de cada nodo."""
    j, bn, _, _ = abrir(ruta)
    nodos = j.get("nodes", [])
    reposo = {n.get("name"): dict(rotation=np.array(n.get("rotation", [0, 0, 0, 1]), float),
                                  translation=np.array(n.get("translation", [0, 0, 0]), float),
                                  scale=np.array(n.get("scale", [1, 1, 1]), float)) for n in nodos}
    out = {}
    for a in j.get("animations", []):
        d = out.setdefault(a.get("name"), {})
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            d[(nodos[c["target"]["node"]].get("name"), c["target"]["path"])] = (
                accesor(j, bn, s["input"])[:, 0].astype(float), accesor(j, bn, s["output"]).astype(float))
    return out, reposo


def muestrear(t, v, x, giro):
    """Interpolación lineal de glTF (esférica aproximada por lineal normalizada en giros) en los tiempos x."""
    i = np.clip(np.searchsorted(t, x, side="right") - 1, 0, len(t) - 1)
    k = np.minimum(i + 1, len(t) - 1)
    den = np.where(t[k] > t[i], t[k] - t[i], 1.0)
    f = np.clip((x - t[i]) / den, 0, 1)[:, None]
    a, b = v[i], v[k]
    if giro:
        b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b)
        ang = np.arccos(np.clip((a * b).sum(1, keepdims=True), -1, 1))
        sen = np.sin(ang)
        ok = sen > 1e-6
        wa = np.where(ok, np.sin((1 - f) * ang) / np.where(ok, sen, 1), 1 - f)
        wb = np.where(ok, np.sin(f * ang) / np.where(ok, sen, 1), f)
        q = wa * a + wb * b
        return q / np.linalg.norm(q, axis=1, keepdims=True)
    return a + (b - a) * f


def error_reduccion(denso, reducido):
    """Error máximo del GLB reducido frente al denso, por animación: giro (grados) y traslación (unidades)."""
    A, _ = canales(denso)
    B, reposo = canales(reducido)
    out = {}
    for anim, cd in A.items():
        eg = et = 0.0
        faltan = 0
        for (hueso, ruta), (t, v) in cd.items():
            if (hueso, ruta) in B.get(anim, {}):
                tb, vb = B[anim][(hueso, ruta)]
                w = muestrear(tb, vb, t, ruta == "rotation")
            else:
                faltan += 1
                w = np.repeat(reposo[hueso][ruta][None], len(t), 0)
            if ruta == "rotation":
                d = np.abs((v * w).sum(1)) / (np.linalg.norm(v, axis=1) * np.linalg.norm(w, axis=1))
                eg = max(eg, float(np.degrees(2 * np.arccos(np.clip(d, 0, 1))).max()))
            elif ruta == "translation":
                et = max(et, float(np.abs(v - w).max()))
        out[anim] = dict(giro_max_grados=round(eg, 3), traslacion_max=round(et, 5), canales_ausentes=faltan)
    return out
