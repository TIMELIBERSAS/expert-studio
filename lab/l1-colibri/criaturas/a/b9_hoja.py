"""ES-0032 · b9 · compone hojas a partir de teselas ya renderizadas, con un rótulo bajo cada una.

Uso: ... -P /work/criaturas/a/b9_hoja.py -- personaje | materiales
Escribe salida/<hoja>.png (tamaño completo) y salida/<hoja>-640.png (reducción para versionar).
"""
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402
import numpy as np  # noqa: E402
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

cual = sys.argv[sys.argv.index("--") + 1]
FONDO = (0.0026, 0.0048, 0.018)
S = cc.SAL

HOJAS = {
    "personaje": (3, 3, [("n-frontal.png", "Frontal · alas extendidas"), ("n-trescuartos.png", "Tres cuartos"),
                         ("n-dorsal.png", "Dorsal · alas extendidas"), ("n-perfil.png", "Perfil"),
                         ("n-cabeza.png", "Primer plano de cabeza"),
                         (None, "Colibrí · hoja de personaje · un solo modelo, Cycles")]),
    "materiales": (2, 2, [(f"n-parche-{m}.png" if m != "optico" else "n-parche.png", ca.ROTULO_MAT[m])
                          for m in ca.MATERIALES]),
}
cols, factor, teselas = HOJAS[cual]


def rotulo(texto, w, h=40):
    sc = cc.limpiar(res=(w, h), muestras=8)
    sc.cycles.use_denoising = False
    cc.mundo(FONDO, 1.0)
    cam = cc.camara((0, -5, 0), (0, 0, 0), orto=w / h)
    cc.texto_cam(cam, texto, -w / h / 2 + 0.35, -0.16, 0.42, color=(0.62, 0.68, 0.80))
    r = cc.render(f"{cc.TMP}/rot.png")
    return cc.leer(r)[..., :3]


im = []
ref = None
for ruta, _t in teselas:
    if ruta:
        ref = cc.leer(f"{S}/{ruta}")[..., :3]
        im.append(ref)
    else:
        im.append(None)
fondo = rotulo("", ref.shape[1], ref.shape[0])
piezas = []
for a, (_r, t) in zip(im, teselas):
    piezas.append(np.vstack([a if a is not None else fondo, rotulo(t, ref.shape[1])]))
filas = [np.hstack(piezas[i:i + cols]) for i in range(0, len(piezas), cols)]
lienzo = np.vstack(filas)
cc.guardar(lienzo, f"{S}/{cual}.png")
h, w = lienzo.shape[:2]
r = lienzo[:h - h % factor, :w - w % factor].reshape(h // factor, factor, w // factor, factor, 3).mean(axis=(1, 3))
cc.guardar(r, f"{S}/{cual}-640.png")
