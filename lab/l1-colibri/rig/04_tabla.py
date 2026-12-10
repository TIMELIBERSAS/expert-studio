# Tablas en Markdown a partir de los JSON de medidas (para que ninguna cifra del documento se escriba a mano).
# Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/04_tabla.py
import json

OUT = "/work/out"
M = {n: json.load(open("%s/medidas_rig_%s.json" % (OUT, n), encoding="utf-8")) for n in ("heroe", "movil")}
L = []


def tabla(cab, filas):
    L.append("| " + " | ".join(cab) + " |")
    L.append("|" + "---|" * len(cab))
    for f in filas:
        L.append("| " + " | ".join(str(x) for x in f) + " |")
    L.append("")


def kb(b):
    return ("%.1f" % (b / 1024)).replace(".", ",")


def num(x, d=3):
    return ("%.*f" % (d, x)).replace(".", ",")


L.append("### GLB exportado")
filas = []
for n, m in M.items():
    g, p = m["glb"], m["glb"]["bytes_por_parte"]
    filas.append([n, g["triangulos"], g["vertices_gpu"], g["skins"][0]["huesos"], g["influencias_max"],
                  " / ".join("%s: %s" % kv for kv in g["influencias_histograma"].items()),
                  kb(m["exportacion"]["entrada_bytes"]), kb(g["bytes"]), kb(p["malla"]), kb(p["pesos_y_huesos"]), kb(p["animacion"])])
tabla(["Nivel", "Triángulos", "Vértices GPU", "Huesos (joints)", "Influencias máx.", "Vértices por n.º de influencias",
       "GLB de entrada (KiB)", "GLB con rig (KiB)", "Malla (KiB)", "Pesos y huesos (KiB)", "Animación (KiB)"], filas)

L.append("### Animaciones del GLB héroe")
tabla(["Animación", "Duración (s)", "Canales", "Giro / traslación", "Claves", "Claves por canal", "KiB", "Huesos"],
      [[a["nombre"], num(a["duracion_s"], 3), a["canales"],
        "%d / %d" % (a["por_ruta"].get("rotation", 0), a["por_ruta"].get("translation", 0)), a["claves"],
        a["claves_por_canal_max"], kb(a["bytes"]), len(a["huesos"])] for a in M["heroe"]["glb"]["animaciones"]])

L.append("### Reducción de claves (héroe)")
filas = []
for k, v in M["heroe"]["exportacion"]["variantes"].items():
    e = v.get("error_frente_a_denso")
    filas.append([k, v["paso"], "sí" if v["optimizar"] else "no", kb(v["bytes"]), kb(v["bytes_animacion"]),
                  sum(a["claves"] for a in v["animaciones"].values())] +
                 ([num(e[a]["giro_max_grados"], 2) for a in ("reposo", "aleteo", "avance")] if e else ["—"] * 3))
tabla(["Variante", "Paso (fotogramas)", "Optimizar", "GLB (KiB)", "Animación (KiB)", "Claves",
       "Error reposo (°)", "Error aleteo (°)", "Error avance (°)"], filas)
L.append("Elegida: **%s** (criterio propio: error ≤ %s° y ≤ %s u)." % (
    M["heroe"]["exportacion"]["elegida"], M["heroe"]["exportacion"]["tolerancia"]["giro_grados"],
    M["heroe"]["exportacion"]["tolerancia"]["traslacion"]))
L.append("")

L.append("### Pesos automáticos (calor de hueso) tal como salen")
filas = []
for n, m in M.items():
    for k, v in m["pesos_automaticos"].items():
        filas.append([n, k, v["vertices"], v["sin_peso"], v["influencias_max"], v["con_mas_de_4"],
                      num(100 * v["peso_en_huesos_ajenos"], 1), v["vertices_con_hueso_ajeno_mayor_10pct"]])
tabla(["Nivel", "Pieza", "Vértices", "Sin peso", "Influencias máx.", "Con más de 4", "Peso en huesos ajenos (%)",
       "Vértices con > 10 % ajeno"], filas)

L.append("### Deformación en poses de prueba: automáticos frente a corregidos")
filas = []
for n, m in M.items():
    for pose in m["deformacion_automaticos"]:
        for juego in ("automaticos", "corregidos"):
            d = m["deformacion_" + juego][pose]
            filas.append([n, pose, juego, "%s – %s" % (num(d["cuerpo"]["min"], 2), num(d["cuerpo"]["max"], 2)),
                          d["cuerpo"]["fuera_de_25pct"], num(100 * (d["cuerpo_volumen"] - 1), 1), d["cuerpo_pliegues"],
                          d["ala_izq"]["fuera_de_25pct"], d["cola"]["fuera_de_25pct"],
                          num(1000 * d["ventosas"]["cambio_distancia_al_cuerpo_max"], 2)])
tabla(["Nivel", "Pose", "Pesos", "Cuerpo: arista mín – máx", "Cuerpo: aristas ±25 %", "Volumen del cuerpo (%)",
       "Pliegues", "Ala izq.: aristas ±25 %", "Cola: aristas ±25 %", "Ventosas: se separan (milésimas de u)"], filas)

L.append("### Tentáculo: onda (A) frente a retardo (B), ciclo de avance del héroe")
t = M["heroe"]["tentaculo"]
filas = []
for k, v in t["metodos"].items():
    filas.append([k, num(v["angulo_local_max_grados"], 2), num(v["punta_recorrido"], 3),
                  " × ".join(num(x, 3) for x in v["punta_extension"]),
                  num(100 * v["energia_fuera_del_primer_armonico"], 1)] +
                 [num(v["reduccion"][p]["angulo_error_max_grados"], 2) for p in ("2", "4", "8")])
tabla(["Método", "Giro local máx. (°)", "Recorrido de la punta (u)", "Extensión de la punta x × y × z (u)",
       "Energía fuera del primer armónico (%)", "Error con 25 claves (°)", "Error con 13 claves (°)", "Error con 7 claves (°)"], filas)
c = t["costura_B_por_ciclos_de_calentamiento"]
tabla(["Ciclos de calentamiento de B"] + list(c), [["Salto de ángulo en la costura (°)"] + [num(v["angulo_max_grados"], 3) for v in c.values()],
                                                    ["Salto de velocidad (°/fotograma)"] + [num(v["salto_velocidad_max_grados"], 3) for v in c.values()]])

L.append("### Colisiones en los ciclos (máximo de cada medida; todas valen 0 en reposo salvo la distancia)")
filas = []
for n, m in M.items():
    for clip, d in m["colisiones"]["ciclos"].items():
        x = d["medidas"]
        filas.append([n, clip + " (" + "+".join(d["capas"]) + ")", d["fotogramas"]] +
                     [x[k]["max"] for k in ("ala_cuerpo_pares", "ala_vertices_dentro_del_cuerpo", "alas_entre_si_pares",
                                             "alas_vertices_al_otro_lado", "ala_cola_pares", "cola_cuerpo_pares",
                                             "cuerpo_autocruces", "cuerpo_pliegues", "ventosas_cola_pares",
                                             "alas_entre_si_pares_con_raiz", "ala_cola_pares_con_raiz")] +
                     [num(x["alas_distancia_min"]["min"], 3)])
tabla(["Nivel", "Ciclo (capas)", "Fotogramas", "Ala–cuerpo", "Vért. de ala dentro", "Ala–ala", "Ala al otro lado", "Ala–cola",
       "Cola–cuerpo", "Cuerpo consigo", "Pliegues", "Ventosas–cola", "Raíces de ala entre sí", "Raíz de ala–cola",
       "Distancia mín. entre alas (u)"], filas)
filas = []
for n, m in M.items():
    for k, v in m["colisiones"]["margenes"].items():
        if isinstance(v, dict):
            filas.append([n, k, v["grados"] if v["grados"] is not None else "sin choque hasta %d" % v["probado_hasta"],
                          ", ".join("%s %d" % kv for kv in v.get("valores", {}).items())])
tabla(["Nivel", "Movimiento forzado", "Primer ángulo con choque (°)", "Qué choca (pares)"], filas)
L.append("Control (%s): %s." % (M["heroe"]["colisiones"]["control"]["pose"],
                                 ", ".join("%s %s" % kv for kv in M["heroe"]["colisiones"]["control"].items() if kv[0] != "pose")))
L.append("")

L.append("### Aleteo: qué frecuencia se lee")
a = M["heroe"]["aleteo_lectura"]
tabla(["Cadencia (fps)", "Aleteo (Hz)", "Muestras por ciclo", "Salto máx. del hombro por fotograma (°)",
       "Frecuencia aparente (Hz)", "¿Se lee?"],
      [[r["fps"], r["hz"], num(r["muestras_por_ciclo"], 1), num(r["salto_max_por_fotograma_grados"], 1),
        r["frecuencia_aparente_hz"], "sí" if r["se_lee"] else "no"] for r in a["tabla"]])
L.append("Criterio: %s. Recorrido del hombro en el ciclo: %s°." % (a["criterio"], a["recorrido_grados"]))
with open(OUT + "/tabla_rig.md", "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")

# Resumen versionable (los JSON completos, uno por nivel, quedan en la jaula y los copia el orquestador).
R = dict(encargo="ES-0023", blender=M["heroe"]["blender"], fps=M["heroe"]["fps"],
         origen="resumen de /work/out/medidas_rig_heroe.json, medidas_rig_movil.json y medidas_video.json, escrito por 04_tabla.py",
         unidades="1 u = viewBox de 400 u del isotipo; ángulos en grados; tamaños en bytes",
         huesos=M["heroe"]["esqueleto"]["nombres"], padres=M["heroe"]["esqueleto"]["padres"], config=M["heroe"]["config"])
for n, m in M.items():
    g = m["glb"]
    d = dict(entrada=m["entrada"], piezas=m["piezas"], largos_de_hueso=m["esqueleto"]["largos"],
             pesos_automaticos=m["pesos_automaticos"], pesos_corregidos=m["pesos_corregidos"], deformacion={},
             colisiones_max_por_ciclo={c: dict(capas=v["capas"], fotogramas=v["fotogramas"],
                                               **{k: x.get("max", x.get("min")) for k, x in v["medidas"].items()})
                                       for c, v in m["colisiones"]["ciclos"].items()},
             colisiones_en_reposo=m["colisiones"]["reposo_sin_animar"], margenes=m["colisiones"]["margenes"],
             control=m["colisiones"]["control"],
             glb=dict(bytes=g["bytes"], bytes_entrada=m["exportacion"]["entrada_bytes"], bytes_por_parte=g["bytes_por_parte"],
                      nodos=g["nodos"], mallas=g["mallas"], triangulos=g["triangulos"], vertices_gpu=g["vertices_gpu"],
                      huesos=g["skins"][0]["huesos"], influencias_max=g["influencias_max"],
                      influencias_histograma=g["influencias_histograma"],
                      animaciones=[{k: a[k] for k in ("nombre", "duracion_s", "canales", "por_ruta", "claves", "claves_por_canal_max",
                                                      "interpolacion", "bytes")} for a in g["animaciones"]]),
             exportacion=dict(elegida=m["exportacion"]["elegida"], tolerancia=m["exportacion"]["tolerancia"],
                              variantes=m["exportacion"]["variantes"]), segundos=m["segundos"])
    for pose in m["deformacion_automaticos"]:
        for juego in ("automaticos", "corregidos"):
            x = m["deformacion_" + juego][pose]
            d["deformacion"]["%s/%s" % (pose, juego)] = dict(
                cuerpo=x["cuerpo"], cuerpo_volumen=x["cuerpo_volumen"], cuerpo_pliegues=x["cuerpo_pliegues"],
                base_tentaculo=x["base_tentaculo"], ala_izq=x["ala_izq"], ala_izq_hombro=x["ala_izq_hombro"],
                cola=x["cola"], ventosas=x["ventosas"])
    R[n] = d
R["tentaculo"] = M["heroe"]["tentaculo"]
R["aleteo_lectura"] = M["heroe"]["aleteo_lectura"]
try:
    R["video"] = json.load(open(OUT + "/medidas_video.json", encoding="utf-8"))
except OSError:
    R["video"] = None


def lineas(v, nivel=0, tope=2):
    """Diccionarios abiertos hasta «tope» niveles; lo de más adentro, en una línea."""
    if not isinstance(v, dict) or nivel >= tope:
        return json.dumps(v, ensure_ascii=False)
    s = " " * (nivel + 1)
    return "{\n" + ",\n".join("%s%s: %s" % (s, json.dumps(k, ensure_ascii=False), lineas(x, nivel + 1, tope)) for k, x in v.items()) + "\n" + " " * nivel + "}"


with open(OUT + "/medidas_rig.json", "w", encoding="utf-8") as f:
    f.write(lineas(R) + "\n")
json.load(open(OUT + "/medidas_rig.json", encoding="utf-8"))
print("LISTO tabla")
