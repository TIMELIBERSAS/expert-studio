"""ES-0018 · 1 y 5 · Planos héroe de la malla real: tres propuestas, con lima y sin lima, color y gris.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m1_heroes.py -- 16x9
     blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/m1_heroes.py -- 9x16

Por formato escribe en /work/out/: heroe-<formato>-<propuesta>.png (tamaño completo, sin lima),
las láminas a media resolución (01 y 04 en 16x9; 02, 03 y 07 en 9x16) y heroes-medidas-<formato>.json.
«Sin lima»: ventosas en azul vivo #1245c8 (laca, iridiscente) o de la misma materia (tallado).
"""
import json
import sys

import numpy as np

sys.path.insert(0, "/work")
import comun as c  # noqa: E402
import malla_comun as mc  # noqa: E402

formato = sys.argv[sys.argv.index("--") + 1]
assert formato in ("16x9", "9x16"), formato
UMBRAL_CAMBIO = 0.04  # diferencia máxima por canal, valores de pantalla 0..1
RECORTE_9X16 = (40, 400)  # filas del plano 360×640 que contienen el ave (lámina 07)

c.limpiar()
raiz, principales, ventosas = mc.cargar("colibri_B_heroe")
mc.camara_heroe(formato)

medidas, color, gris, lima = {}, [], [], []
for clave, rotulo, _fam, esquema in mc.PROPUESTAS:
    c.iluminar(esquema, (0, 0, 0))
    sin = "ninguno" if clave == "tallado" else "azul"
    par = {}
    for acento in ("lima", sin):
        mc.vestir(principales, ventosas, clave, acento)
        rgba = c.leer(c.render(f"{c.TMP}/heroe-{formato}-{clave}-{acento}.png"))
        m = mc.medir(rgba)
        medidas[f"{clave}+{acento}"] = m
        print("MEDIDA", formato, clave, acento, m)
        par[acento] = (c.sobre_fondo(rgba), m)
    comp, m = par[sin]
    # parte del encuadre que cambia al pasar de ventosas lima a «sin lima» (mismo encuadre y luz):
    # mide dónde se nota el acento, sea cual sea su color. Umbral en valores de pantalla.
    dif = np.abs(par["lima"][0] - comp).max(axis=-1)
    cambio = {"imagen_que_cambia_pct": round(float((dif > UMBRAL_CAMBIO).mean() * 100), 3),
              "umbral": UMBRAL_CAMBIO, "frente_a": sin}
    medidas[f"{clave}:cambio-de-acento"] = cambio
    print("MEDIDA", formato, clave, "cambio-de-acento", cambio)
    c.guardar(comp, f"{c.SALIDA}/heroe-{formato}-{clave}.png")
    corto = rotulo.split(" · ")[0]
    if formato == "16x9":
        color.append((mc.mitad(comp), corto))
        color.append((mc.mitad(c.gris(comp)), f"en gris · vacío {mc.n(m['encuadre_vacio_pct'], 0)} % · borde {mc.n(m['contraste_borde_pct'], 0)} %"))
    else:
        color.append((mc.mitad(comp), corto.split(":")[0]))
        gris.append((mc.mitad(c.gris(comp)), f"vacío {mc.n(m['encuadre_vacio_pct'], 0)} % · borde {mc.n(m['contraste_borde_pct'], 0)} %"))
    nota_sin = "misma materia" if sin == "ninguno" else "azul vivo"
    if formato == "16x9":
        lima.append((mc.mitad(par["lima"][0]), f"{corto.split(':')[0]} · lima {mc.n(par['lima'][1]['lima_pct'], 2)} % del encuadre"))
        lima.append((mc.mitad(comp), f"sin lima ({nota_sin}) · lima {mc.n(m['lima_pct'], 2)} %"))
    else:
        # recorte de la zona del ave para que el par quepa lado a lado en 640 px
        f0, f1 = RECORTE_9X16
        lima.append((mc.mitad(par["lima"][0][f0:f1]), f"{corto.split(':')[0].split(' ')[0]} · lima {mc.n(par['lima'][1]['lima_pct'], 3)} %"))
        lima.append((mc.mitad(comp[f0:f1]), f"sin lima ({nota_sin})"))

if formato == "16x9":
    c.hoja(color, 2, f"{c.SALIDA}/01-heroes-16x9.png", "Malla real B héroe · tres propuestas, color y gris · exploración, sin lima")
    c.hoja(lima, 2, f"{c.SALIDA}/04-lima-frente-a-sin-lima.png", "Ventosas lima (no autorizada) frente a sin lima · mismo encuadre")
else:
    c.hoja(color, 3, f"{c.SALIDA}/02-heroes-9x16-color.png", "Malla real B héroe · 9:16 · exploración, sin lima")
    c.hoja(gris, 3, f"{c.SALIDA}/03-heroes-9x16-gris.png", "Las mismas en gris · «borde» es contraste, no silueta")
    c.hoja(lima, 2, f"{c.SALIDA}/07-lima-frente-a-sin-lima-9x16.png", "9:16 · lima (no autorizada) | sin lima · recorte")
with open(f"{c.SALIDA}/heroes-medidas-{formato}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
