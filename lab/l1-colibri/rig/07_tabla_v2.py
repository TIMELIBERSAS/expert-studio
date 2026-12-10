# Resumen versionable de la V2 y comparación con la V1, para que ninguna cifra del documento se escriba a mano.
# Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 --quiet -P /work/rig/07_tabla_v2.py
# Lee /work/out/medidas_rig.json (V1, escrito por 04_tabla.py) y /work/out/v2/medidas_rig_v2_<nivel>.json (05_rig_v2.py).
# Escribe /work/out/v2/medidas_rig_v2.json y /work/out/v2/tabla_rig_v2.md.
import json

OUT = "/work/out/v2"
V1 = json.load(open("/work/out/medidas_rig.json", encoding="utf-8"))
V2 = {n: json.load(open("%s/medidas_rig_v2_%s.json" % (OUT, n), encoding="utf-8")) for n in ("heroe", "movil")}
L = []


def tabla(cab, filas):
    L.append("| " + " | ".join(cab) + " |")
    L.append("|" + "---|" * len(cab))
    for f in filas:
        L.append("| " + " | ".join(str(x) for x in f) + " |")
    L.append("")


def num(x, d=2):
    return ("%.*f" % (d, x)).replace(".", ",")


def kb(b):
    return num(b / 1024, 1)


def est(e):
    """Estiramiento de aristas resumido: mínimo, máximo, cuántas cambian más de un 25 % y de cuántas."""
    return dict(min=e["min"], max=e["max"], fuera_de_25pct=e.get("fuera_de_25pct", e.get("fuera_de_25pct_max")), aristas=e["aristas"])


def celda(e):
    return "%s – %s · %d de %d" % (num(e["min"]), num(e["max"]), e["fuera_de_25pct"], e["aristas"])


# Qué zona responde a cada prueba. En la V1 el ala era una pieza suelta (sin manguito) y el cuello se medía
# sobre todo el cuerpo; en la V2 hay además zonas propias (manguito, cuello y cabeza).
PRUEBAS = [("hombro", "alas_abajo", "ala_izq", "alas_abajo_100", "ala_izq", "ala bajada 100° respecto al reposo; pieza del ala izquierda"),
           ("hombro", None, None, "alas_abajo", "ala_izq", "ala bajada 80° (límite libre de la V2); pieza del ala izquierda"),
           ("hombro", "alas_abajo", "cuerpo", "alas_abajo_100", "cuerpo", "ala bajada 100°; cuánto arrastra al cuerpo"),
           ("cuello", "cuello", "cuerpo", "cuello", "cuerpo", "cuello 18° + cabeza 14°; todo el cuerpo"),
           ("tentaculo", "tentaculo_enrosca", "base_tentaculo", "tentaculo_enrosca", "base_tentaculo", "−12° por hueso; base del tentáculo"),
           ("tentaculo", "tentaculo_enrosca", "cuerpo", "tentaculo_enrosca", "cuerpo", "−12° por hueso; todo el cuerpo"),
           ("tentaculo", "tentaculo_estira", "cuerpo", "tentaculo_estira", "cuerpo", "+12° por hueso; todo el cuerpo"),
           ("tentaculo", "tentaculo_lateral", "cuerpo", "tentaculo_lateral", "cuerpo", "12° laterales por hueso; todo el cuerpo")]

R = dict(encargo="ES-0023 V2", blender=V2["heroe"]["blender"],
         origen="resumen de /work/out/v2/medidas_rig_v2_heroe.json y medidas_rig_v2_movil.json, y de /work/out/medidas_rig.json (V1), escrito por 07_tabla_v2.py",
         unidades="1 u = viewBox de 400 u del isotipo; ángulos en grados respecto al reposo; estiramiento = largo de arista / largo en reposo",
         aviso="V1 y V2 son mallas, poses de reposo y ejes de ala distintos: la comparación es de la misma prueba, no del mismo vértice",
         comparacion={})
filas = []
for nivel in ("heroe", "movil"):
    d1, d2 = V1[nivel]["deformacion"], V2[nivel]["deformacion_corregidos"]
    comp = []
    for zona, p1, z1, p2, z2, que in PRUEBAS:
        a = est(d1[p1 + "/corregidos"][z1]) if p1 else None
        b = est(d2[p2][z2])
        comp.append(dict(zona=zona, prueba=que, v1=a, v2=b))
        filas.append([nivel, zona, que, celda(a) if a else "—", celda(b)])
    for p2, z2, que in (("alas_abajo", "manguito_izq", "ala bajada 80°; manguito del ala izquierda (solo existe en la V2)"),
                        ("alas_arriba", "manguito_izq", "ala subida 40°; manguito del ala izquierda (solo existe en la V2)"),
                        ("cuello", "cuello_y_cabeza", "cuello 18° + cabeza 14°; zona de cuello y cabeza (solo se midió en la V2)")):
        b = est(d2[p2][z2])
        comp.append(dict(zona=z2, prueba=que, v1=None, v2=b))
        filas.append([nivel, z2, que, "—", celda(b)])
    for p in ("cuello", "tentaculo_enrosca", "alas_abajo"):
        k2 = "alas_abajo_100" if p == "alas_abajo" else p
        comp.append(dict(zona="volumen del cuerpo", prueba=p, v1=d1[p + "/corregidos"]["cuerpo_volumen"], v2=d2[k2]["cuerpo_volumen"]))
    R["comparacion"][nivel] = comp
L.append("### V1 frente a V2: la misma prueba con los pesos finales de cada una")
L.append("Cada celda: arista más corta – más larga (1 = reposo) · aristas que cambian más de un 25 % de las de la zona.")
L.append("")
tabla(["Nivel", "Zona", "Prueba", "V1", "V2"], filas)

L.append("### Recorridos libres de la V2 con huesos")
filas = []
for nivel, m in V2.items():
    r = m["recorridos"]
    filas.append([nivel, "%d a %d" % tuple(r["alas"]["libre"]), "%d a %d" % tuple(r["modelado_ES0019"]["alas"]),
                  "%d a %d" % tuple(r["tentaculo_perfil_por_hueso"]["libre"]), "%d a %d" % tuple(r["tentaculo_lateral_por_hueso"]["libre"]),
                  "%d a %d" % tuple(r["tentaculo_curva_total"] if "tentaculo_curva_total" in r else r["modelado_ES0019"]["tentaculo_curva_total"])])
tabla(["Nivel", "Alas, hombro (°)", "Alas según modelado (°)", "Tentáculo de perfil, por hueso (°)",
       "Tentáculo lateral, por hueso (°)", "Tentáculo según modelado, curva total (°)"], filas)

L.append("### Ciclos de la V2")
filas = []
for nivel, m in V2.items():
    a = m["ciclos"]["aleteo"]
    for clip, d in m["colisiones"]["ciclos"].items():
        x, e = d["medidas"], m["colisiones"]["estiramiento_en_ciclos"][clip]
        auto = x.get("cuerpo_autocruces")
        filas.append([nivel, clip + " (" + "+".join(d["capas"]) + ")", d["fotogramas"], x["ala_cuerpo_pares"]["max"],
                      x["alas_entre_si_pares"]["max"], "%d (reposo %d)" % (auto["max"], auto["reposo"]) if auto else "—",
                      e["cuerpo"]["fuera_de_25pct_max"], e["manguito_izq"]["fuera_de_25pct_max"],
                      "%s – %s" % (num(e["manguito_izq"]["min"]), num(e["manguito_izq"]["max"]))])
tabla(["Nivel", "Ciclo (capas)", "Fotogramas", "Ala–cuerpo (pares)", "Ala–ala (pares)", "Cuerpo consigo (pares)",
       "Cuerpo: aristas ±25 %", "Manguito izq.: aristas ±25 %", "Manguito: arista mín – máx"], filas)
a = V2["heroe"]["ciclos"]["aleteo"]
L.append("Aleteo: hombro de %s° a %s° (recorrido %s°), torsión %s°, %d fotogramas (%s Hz). Margen hasta el choque: %s° arriba y %s° abajo en el héroe; %s° y %s° en el móvil." % (
    num(a["hombro_min"], 0), num(a["hombro_max"], 0), num(a["recorrido_grados"], 0), num(a["torsion"], 0), a["fotogramas"], num(a["hz"], 0),
    num(a["margen_arriba_y_abajo"][0], 0), num(a["margen_arriba_y_abajo"][1], 0),
    num(V2["movil"]["ciclos"]["aleteo"]["margen_arriba_y_abajo"][0], 0), num(V2["movil"]["ciclos"]["aleteo"]["margen_arriba_y_abajo"][1], 0)))
L.append("")

L.append("### GLB de la V2 con rig")
filas = []
for nivel, m in V2.items():
    g, p = m["glb"], m["glb"]["bytes_por_parte"]
    filas.append([nivel, g["triangulos"], g["vertices_gpu"], g["skins"][0]["huesos"], g["influencias_max"], len(g["primitivas"]),
                  g["materiales"], kb(g["entrada_bytes"]), kb(g["bytes"]), kb(p["malla"]), kb(p["pesos_y_huesos"]), kb(p["animacion"]),
                  " / ".join("%s %d c, %d claves" % (x["nombre"], x["canales"], x["claves"]) for x in g["animaciones"])])
tabla(["Nivel", "Triángulos", "Vértices GPU", "Huesos", "Influencias máx.", "Primitivas", "Materiales", "Entrada (KiB)",
       "Con rig (KiB)", "Malla (KiB)", "Pesos y huesos (KiB)", "Animación (KiB)", "Animaciones"], filas)

L.append("### Pesos automáticos en la V2 (calor de hueso, tal como salen)")
filas = []
for nivel, m in V2.items():
    for k, v in m["pesos_automaticos"].items():
        filas.append([nivel, k, v["vertices"], v["sin_peso"], v["influencias_max"], v["con_mas_de_4"]])
tabla(["Nivel", "Pieza", "Vértices", "Sin peso", "Influencias máx.", "Con más de 4"], filas)

for nivel, m in V2.items():
    g = m["glb"]
    R[nivel] = dict(
        entrada=m.get("entrada"), piezas=m["piezas"], config=m.get("config"),
        esqueleto={k: m["esqueleto"][k] for k in ("nombres", "padres", "largos", "cabezas", "horquilla", "pivotes", "eje_aleteo",
                                                  "manguito", "radio_enterrado") if k in m["esqueleto"]},
        pesos_automaticos=m["pesos_automaticos"], pesos_corregidos=m["pesos_corregidos"],
        deformacion={"%s/%s" % (pose, j): {z: (est(x) if isinstance(x, dict) and "aristas" in x else x)
                                             for z, x in m["deformacion_" + j][pose].items()
                                             if z in ("cuerpo", "cuerpo_volumen", "cuerpo_pliegues", "base_tentaculo", "ala_izq", "cola",
                                                      "cuello_y_cabeza", "manguito_izq", "ventosas")}
                     for j in ("automaticos", "corregidos") for pose in m["deformacion_" + j]},
        choques_en_reposo=m["choques_en_reposo"], recorridos=m["recorridos"], ciclos=m["ciclos"],
        colisiones_por_ciclo={c: dict(capas=v["capas"], fotogramas=v["fotogramas"], **v["medidas"])
                              for c, v in m["colisiones"]["ciclos"].items()},
        estiramiento_en_ciclos=m["colisiones"]["estiramiento_en_ciclos"], control=m["colisiones"]["control"],
        glb=dict(bytes=g["bytes"], bytes_entrada=g["entrada_bytes"], bytes_por_parte=g["bytes_por_parte"], nodos=g["nodos"],
                 mallas=g["mallas"], materiales=g["materiales_nombres"], extensiones=g["extensiones"], triangulos=g["triangulos"],
                 vertices_gpu=g["vertices_gpu"], huesos=g["skins"][0]["huesos"], influencias_max=g["influencias_max"],
                 influencias_histograma=g["influencias_histograma"], primitivas=g["primitivas"],
                 animaciones=[{k: a[k] for k in ("nombre", "duracion_s", "canales", "por_ruta", "claves", "claves_por_canal_max",
                                                 "interpolacion", "bytes")} for a in g["animaciones"]]),
        segundos=m.get("segundos"))


def lineas(v, nivel=0, tope=2):
    """Diccionarios abiertos hasta «tope» niveles; lo de más adentro, en una línea."""
    if not isinstance(v, dict) or nivel >= tope:
        return json.dumps(v, ensure_ascii=False)
    s = " " * (nivel + 1)
    return "{\n" + ",\n".join("%s%s: %s" % (s, json.dumps(k, ensure_ascii=False), lineas(x, nivel + 1, tope)) for k, x in v.items()) + "\n" + " " * nivel + "}"


with open(OUT + "/tabla_rig_v2.md", "w", encoding="utf-8") as f:
    f.write("\n".join(L) + "\n")
with open(OUT + "/medidas_rig_v2.json", "w", encoding="utf-8") as f:
    f.write(lineas(R) + "\n")
json.load(open(OUT + "/medidas_rig_v2.json", encoding="utf-8"))
print("LISTO tabla V2")
