"""ES-0016 · 5 · Dos combinaciones material + luz, como propuesta. Hoja en color y la misma en gris.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/05_propuestas.py
"""
import json
import sys

sys.path.insert(0, "/work")
import comun as c  # noqa: E402

PROPUESTAS = [
    ("laca", "borde-y-clave", "1 · Laca azul tinta + contraluz de borde con principal baja"),
    ("iridiscente", "entorno-y-borde", "2 · Iridiscente contenido + entorno procedural con borde trasero"),
]

c.limpiar()
principales, acentos = c.sustituto()
c.camara(lente=46, mira=(-1.80, 0.0, -0.05), res=(640, 284))

color, grises, medidas = [], [], {}
for fam, esq, rot in PROPUESTAS:
    c.vestir(principales, acentos, fam, "marca")
    c.iluminar(esq)
    rgba = c.leer(c.render(f"{c.TMP}/prop-{fam}-{esq}.png"))
    comp = c.sobre_fondo(rgba)
    pct, dl, sd = c.contraste_de_borde(rgba)
    m = {"contraste_borde_pct": round(pct, 1), "delta_L_borde": round(dl, 3),
         "desviacion_L_interior": round(sd, 3),
         "encuadre_vacio_pct": round(float((rgba[..., 3] < 0.5).mean() * 100), 1),
         "lima_pct": round(c.porcentaje_lima(comp), 2)}
    medidas[f"{fam}+{esq}"] = m
    print("MEDIDA", fam, esq, m)
    color.append((comp, rot))
    grises.append((c.gris(comp), f"{rot[:1]} en gris · contraste de borde {pct:.0f} % · vacío {m['encuadre_vacio_pct']:.0f} % · lima {m['lima_pct']:.1f} %".replace(".", ",")))

c.hoja(color, 1, f"{c.SALIDA}/06-propuestas.png", "Dos propuestas material + luz (objeto sustituto; no es decisión)")
c.hoja(grises, 1, f"{c.SALIDA}/07-propuestas-gris.png", "Las mismas desaturadas: ¿sigue habiendo riqueza sin color?")
with open(f"{c.SALIDA}/propuestas-medidas.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
