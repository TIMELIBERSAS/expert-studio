"""ES-0020 · D y E · Luz antes/después respecto a la V1 y control de reflejos.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v5_luz_y_reflejos.py -- luz
     blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v5_luz_y_reflejos.py -- reflejos

«luz»: 06-luz-antes-despues.png y luz-medidas.json. Encuadre héroe 16:9 a 640×360, mostrado a la mitad.
  Antes = esquema de la V1 («borde-y-clave»); después = esquema V2 del material.
«reflejos»: 05-reflejos.png y reflejos-medidas.json. Nueve teselas a 426×240, mostradas a la mitad.
  La última es la única variante con lima, y solo en el entorno: la franja de luz baja.
"""
import json
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

modo = sys.argv[sys.argv.index("--") + 1]
assert modo in ("luz", "reflejos"), modo

sc = v.limpiar()
raiz, P = v.cargar("colibri_B_heroe")
v.camara_heroe("16x9")
medidas = {}


def toma(clave, rgba, z, extra=None):
    m = v.medir(rgba, z)
    m.update(v.brillos(rgba))
    m.update(extra or {})
    medidas[clave] = m
    print("MEDIDA", clave, m)
    return m


if modo == "luz":
    z = v.zonas(P)
    t = []
    for nombre, antes, despues in (("Laca", ("laca-v1", "v1"), ("laca", "laca")),
                                   ("Cristal", ("cristal", "v1"), ("cristal", "cristal")),
                                   ("Híbrido C1", ("hibrido-alas", "v1"), ("hibrido-alas", "hibrido"))):
        for etapa, (reparto, luz) in (("antes", antes), ("después", despues)):
            v.vestir(P, reparto)
            v.iluminar(luz)
            rgba = v.render(f"{v.TMP}/luz-{reparto}-{luz}.png")
            m = toma(f"{reparto}+luz-{luz}", rgba, z, {"reparto": reparto, "luz": luz, "etapa": etapa})
            zz = m["zonas"]
            que = "V1: material y luz" if (reparto, luz) == ("laca-v1", "v1") else f"luz {'V1' if luz == 'v1' else 'V2'}"
            t.append((v.reducir(c.sobre_fondo(rgba), 2),
                      f"{nombre} · {que} · vientre {v.n(zz['vientre']['fundido_pct'], 0)} · tentáculo {v.n(zz['tentaculo']['fundido_pct'], 0)} · alas {v.n(zz['alas']['fundido_pct'], 0)}"))
    c.hoja(t, 2, f"{v.SAL}/06-luz-antes-despues.png", "Luz · antes (V1) | después (V2 por material) · cifras: % de la zona fundido con el fondo")
    medidas["esquemas"] = {k: [{"nombre": a, "posicion": list(b), "vatios": w, "tamano": s, "color": list(col)}
                               for a, b, w, s, col in v.LUCES[k]] for k in ("v1", "laca", "cristal", "hibrido")}
    with open(f"{v.SAL}/luz-medidas.json", "w", encoding="utf-8") as f:
        json.dump(medidas, f, indent=1, ensure_ascii=False)
else:
    sc.render.resolution_x, sc.render.resolution_y = 426, 240
    z = v.zonas(P)
    t = []

    def tesela(clave, rotulo, reparto, luz, ajustes=(), **kw):
        mats = v.vestir(P, reparto)
        for mat, entrada, valor in ajustes:
            v.ajustar(mats, mat, entrada, valor)
        v.iluminar(luz, **kw)
        rgba = v.render(f"{v.TMP}/reflejos-{clave}.png")
        m = toma(clave, rgba, z, {"reparto": reparto, "luz": luz, "ajustes": [list(map(str, a)) for a in ajustes],
                                  "opciones_de_luz": {k: (sorted(x) if isinstance(x, set) else str(x)) for k, x in kw.items()}})
        t.append((v.reducir(c.sobre_fondo(rgba), 2), rotulo.format(**m)))
        return m

    delante = {"principal", "vientre"}
    detras = {"borde-izq", "borde-der", "borde-alto", "bajo-atras"}
    tesela("laca-delante", "A · solo luces delanteras", "laca", "laca", solo=delante)
    tesela("laca-detras", "A · solo luces traseras", "laca", "laca", solo=detras)
    tesela("laca-final", "A · todas · {manchas_de_brillo} manchas", "laca", "laca")
    tesela("laca-pulida-paneles-pequenos", "A · capa 0, panel ×¼ · {manchas_de_brillo} m.",
           "laca", "laca", [("laca", "Coat Roughness", 0.0)], tam=0.25)
    tesela("laca-satinada", "A · capa 0,15 · {manchas_de_brillo} manchas", "laca", "laca", [("laca", "Coat Roughness", 0.15)])
    for ior in (1.33, 1.52, 1.75):
        tesela(f"cristal-ior-{ior}", "B · IOR " + v.n(ior, 2) + " · brillo {brillo_pct_del_objeto} %", "cristal", "cristal",
               [("cristal", "IOR", ior), ("cristal-fino", "IOR", ior)])
    m = tesela("laca-franja-lima", "A · franja lima · lima {lima_pct} %", "laca", "laca",
               color={"vientre": v.LIMA_LUZ})
    c.hoja(t, 3, f"{v.SAL}/05-reflejos.png", "Reflejos · de dónde viene cada brillo, cómo se rompe y el índice del cristal")
    with open(f"{v.SAL}/reflejos-medidas.json", "w", encoding="utf-8") as f:
        json.dump(medidas, f, indent=1, ensure_ascii=False)
