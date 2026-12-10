"""ES-0020 · A, B, C · Planos héroe de laca, cristal y los dos híbridos, color y gris, con medidas por zona.

Mismo encuadre y misma cámara que la V1 (malla_comun.camara_heroe). Cada material con su esquema
de luz V2 (v2_comun.LUZ_DE). Sin lima.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v4_comparativa.py -- 16x9
     blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/v2/v4_comparativa.py -- 9x16
Escribe en /work/v2/out/: heroe-<formato>-<reparto>.png (tamaño completo), heroes-<formato>.json y
las láminas 01 y 04 (16x9) o 02 y 03 (9x16).
"""
import json
import sys

sys.path.insert(0, "/work/v2")
import v2_comun as v  # noqa: E402
from v2_comun import c  # noqa: E402

formato = sys.argv[sys.argv.index("--") + 1]
assert formato in ("16x9", "9x16"), formato
REPARTOS = ["laca", "cristal", "hibrido-alas", "hibrido-nucleo"]

v.limpiar()
raiz, P = v.cargar("colibri_B_heroe")
v.camara_heroe(formato)
z = v.zonas(P)
medidas, comp = {"formato": formato, "zonas_px": {k: int(m.sum()) for k, m in z.items()}}, {}
for reparto in REPARTOS:
    v.vestir(P, reparto)
    v.iluminar(v.LUZ_DE[reparto])
    rgba = v.render(f"{v.TMP}/heroe-{formato}-{reparto}.png")
    m = v.medir(rgba, z)
    m.update(v.brillos(rgba))
    m["luz"] = v.LUZ_DE[reparto]
    medidas[reparto] = m
    print("MEDIDA", formato, reparto, m)
    comp[reparto] = c.sobre_fondo(rgba)
    c.guardar(comp[reparto], f"{v.SAL}/heroe-{formato}-{reparto}.png")


def pie(reparto):
    m = medidas[reparto]
    zz = m["zonas"]
    return (f"gris · fundido {v.n(m['objeto_fundido_pct'], 0)} % · vientre {v.n(zz['vientre']['fundido_pct'], 0)} %"
            f" · tentáculo {v.n(zz['tentaculo']['fundido_pct'], 0)} %")


if formato == "16x9":
    t = []
    for r in REPARTOS[:3]:
        t.append((v.reducir(comp[r], 2), v.ROTULOS[r]))
        t.append((v.reducir(c.gris(comp[r]), 2), pie(r)))
    c.hoja(t, 2, f"{v.SAL}/01-abc-16x9.png", "Malla B V1 (provisional) · A, B y C en color y gris · misma cámara · exploración")
    t = []
    for r in REPARTOS[2:]:
        t.append((v.reducir(comp[r], 2), v.ROTULOS[r]))
        t.append((v.reducir(c.gris(comp[r]), 2), pie(r)))
    c.hoja(t, 2, f"{v.SAL}/04-hibridos-16x9.png", "C · dos repartos de translucidez selectiva · color y gris")
else:
    cortos = {"laca": "A · Laca refinada", "cristal": "B · Cristal óptico", "hibrido-alas": "C1 · Laca + alas de cristal"}
    c.hoja([(v.reducir(comp[r], 2), cortos[r]) for r in REPARTOS[:3]], 3, f"{v.SAL}/02-abc-9x16-color.png",
           "Malla B V1 (provisional) · A, B y C1 en 9:16 · exploración")
    c.hoja([(v.reducir(c.gris(comp[r]), 2), f"fundido {v.n(medidas[r]['objeto_fundido_pct'], 0)} % · tent. {v.n(medidas[r]['zonas']['tentaculo']['fundido_pct'], 0)} %")
            for r in REPARTOS[:3]], 3, f"{v.SAL}/03-abc-9x16-gris.png", "Las mismas en gris · «fundido» = parte que no se separa del fondo")
with open(f"{v.SAL}/heroes-{formato}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
