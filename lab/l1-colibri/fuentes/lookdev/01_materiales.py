"""ES-0016 · 1 · Familias de material en la misma escena y luz. Dos hojas: marca y neutro.

Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/01_materiales.py -- [marca|neutro|todo] [familia]
"""
import sys

sys.path.insert(0, "/work")
import comun as c  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
cual = args[0] if args else "todo"
solo = args[1] if len(args) > 1 else None

c.limpiar()
principales, acentos = c.sustituto()
c.camara()
c.iluminar("estudio")

for pal in (["marca", "neutro"] if cual == "todo" else [cual]):
    teselas = []
    for fam in ([solo] if solo else c.FAMILIAS):
        c.vestir(principales, acentos, fam, pal)
        ruta = c.render(f"{c.TMP}/mat-{pal}-{fam}.png")
        teselas.append((c.sobre_fondo(c.leer(ruta)), c.ROTULOS[fam]))
    nombre = f"01-materiales-{pal}.png" if pal == "marca" else f"02-materiales-{pal}.png"
    if solo:
        nombre = f"prueba-{pal}-{solo}.png"
    titulo = ("Paleta de marca: azul #1245c8 / #0e1b58, acento lima #c7f44d" if pal == "marca"
              else "Neutro: gris 0,45 en todo; el color que queda es del material")
    c.hoja(teselas, 2, f"{c.SALIDA}/{nombre}", None if solo else titulo)
