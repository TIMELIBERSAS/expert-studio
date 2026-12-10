"""ES-0037 · u9 · reducciones para versionar y hoja con los fotogramas.

Uso: ... -P /work/criaturas/a/u9_hoja.py
Lee salida/f02-revelacion.png, f03-vida.png, f05-ecosistema.png (y f04-movimiento.png si existe).
Escribe salida/<nombre>-640.png (640×360 cada uno) y salida/fotogramas-640.png (rejilla 2×2 de 320×180,
en el orden del guion).
"""
import os
import sys

sys.path.insert(0, "/work/criaturas/a")
import bpy  # noqa: E402,F401
import numpy as np  # noqa: E402
import criatura_comun as cc  # noqa: E402

S = cc.SAL
NOMBRES = ["f02-revelacion", "f03-vida", "f04-movimiento", "f05-ecosistema"]


def a_tamano(a, w, h):
    """Reducción por promedio de área a w×h exactos (el origen es múltiplo o casi)."""
    H, W = a.shape[:2]
    ys = (np.arange(h + 1) * H / h).astype(int)
    xs = (np.arange(w + 1) * W / w).astype(int)
    filas = np.add.reduceat(a, ys[:-1], axis=0) / np.diff(ys)[:, None, None]
    return np.add.reduceat(filas, xs[:-1], axis=1) / np.diff(xs)[None, :, None]


celdas = []
for n in NOMBRES:
    ruta = f"{S}/{n}.png"
    if not os.path.exists(ruta):
        print("FALTA", ruta)
        celdas.append(np.zeros((180, 320, 3)) + np.array([0.02, 0.03, 0.09]))
        continue
    a = cc.leer(ruta)[..., :3].astype(np.float64)
    cc.guardar(a_tamano(a, 640, 360), f"{S}/{n}-640.png")
    celdas.append(a_tamano(a, 320, 180))
cc.guardar(np.vstack([np.hstack(celdas[:2]), np.hstack(celdas[2:])]), f"{S}/fotogramas-640.png")
