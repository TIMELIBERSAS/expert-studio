"""ES-0016 · 3 · Cuatro esquemas de luz sobre el mismo objeto y material. Hoja en color y en gris, con medición.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/03_luces.py -- [familia]

Con «laca» (por defecto) escribe las hojas entregadas 03-luces.png y 04-luces-gris.png.
Con cualquier otra familia escribe luces-<familia>.png y luces-<familia>-gris.png, sin pisar las de laca.
Siempre escribe luces-medidas-<familia>.json.
"""
import json
import sys

sys.path.insert(0, "/work")
import comun as c  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
fam = args[0] if args else "laca"

c.limpiar()
principales, acentos = c.sustituto()
c.vestir(principales, acentos, fam, "marca")
# encuadre con espacio negativo: el objeto ocupa el tercio derecho
c.camara(lente=62, mira=(-1.15, 0.0, 0.0), res=(320, 220))

color, grises, medidas = [], [], {}
for esq in ["contraluz", "lateral", "cenital", "entorno"]:
    c.iluminar(esq)
    rgba = c.leer(c.render(f"{c.TMP}/luz-{fam}-{esq}.png"))
    comp = c.sobre_fondo(rgba)
    pct, dl, sd = c.contraste_de_borde(rgba)
    vacio = float((rgba[..., 3] < 0.5).mean() * 100)
    lima = c.porcentaje_lima(comp)
    medidas[esq] = {"contraste_borde_pct": round(pct, 1), "delta_L_borde": round(dl, 3),
                    "desviacion_L_interior": round(sd, 3), "encuadre_vacio_pct": round(vacio, 1),
                    "lima_pct": round(lima, 2)}
    color.append((comp, c.ROTULOS_LUZ[esq]))
    grises.append((c.gris(comp), f"{c.ROTULOS_LUZ[esq][:1]} · contraste de borde {pct:.0f} % · variación interior {sd:.2f}".replace(".", ",")))
    print("MEDIDA", esq, medidas[esq])

if fam == "laca":
    ruta_color, ruta_gris = f"{c.SALIDA}/03-luces.png", f"{c.SALIDA}/04-luces-gris.png"
else:
    ruta_color, ruta_gris = f"{c.SALIDA}/luces-{fam}.png", f"{c.SALIDA}/luces-{fam}-gris.png"
c.hoja(color, 2, ruta_color, f"Cuatro esquemas de luz · mismo objeto, misma {c.ROTULOS[fam].split(' · ')[0].lower()}")
c.hoja(grises, 2, ruta_gris, "Los mismos en gris · borde con |ΔL| > 0,06 frente al fondo (contraste, no silueta)")
with open(f"{c.SALIDA}/luces-medidas-{fam}.json", "w", encoding="utf-8") as f:
    json.dump(medidas, f, indent=1, ensure_ascii=False)
