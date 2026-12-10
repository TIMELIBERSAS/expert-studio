# Recorta la referencia de apertura en capas para el híbrido y rellena el fondo.
# Se ejecuta dentro de la jaula con el Python de Blender (solo numpy y biblioteca estándar).
# Entrada: /work/ref/apertura.rgb (1672x941 rgb24). Salida: /work/salida/*.png y capas.json
import json
import os
import struct
import zlib

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

W, H = 1672, 941
SAL = "/work/salida"
os.makedirs(SAL, exist_ok=True)
img = np.fromfile("/work/ref/apertura.rgb", dtype=np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0


def png(ruta, arr):
    a = np.clip(arr * 255 + 0.5, 0, 255).astype(np.uint8)
    h, w, c = a.shape
    crudo = b"".join(b"\x00" + a[y].tobytes() for y in range(h))

    def trozo(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    with open(ruta, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + trozo(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {3: 2, 4: 6}[c], 0, 0, 0))
                + trozo(b"IDAT", zlib.compress(crudo, 6)) + trozo(b"IEND", b""))


def raster(poli, ss=4):
    p = np.array(poli, np.float64) * ss
    hh, ww = H * ss, W * ss
    m = np.zeros((hh, ww), np.uint8)
    x0, y0 = p[:, 0], p[:, 1]
    x1, y1 = np.roll(x0, -1), np.roll(y0, -1)
    for y in range(max(int(y0.min()), 0), min(int(np.ceil(y0.max())) + 1, hh)):
        yc = y + 0.5
        c = ((y0 <= yc) & (y1 > yc)) | ((y1 <= yc) & (y0 > yc))
        if not c.any():
            continue
        xs = np.sort(x0[c] + (yc - y0[c]) * (x1[c] - x0[c]) / (y1[c] - y0[c]))
        for a, b in zip(xs[::2], xs[1::2]):
            m[y, max(int(round(a)), 0):min(int(round(b)), ww)] = 1
    return m.reshape(H, ss, W, ss).mean(axis=(1, 3)).astype(np.float32)


def caja(a, r):
    p = np.pad(a, ((r + 1, r), (r + 1, r)), mode="edge")
    c = p.cumsum(0, dtype=np.float64).cumsum(1)
    k = 2 * r + 1
    return ((c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)).astype(np.float32)


def gauss(a, r):
    if a.ndim == 3:
        return np.stack([gauss(a[..., i], r) for i in range(a.shape[2])], -1)
    for _ in range(3):
        a = caja(a, r)
    return a


def extremo(a, r, op):
    if a.ndim == 3:
        return np.stack([extremo(a[..., i], r, op) for i in range(a.shape[2])], -1)
    for eje in (0, 1):
        pad = ((r, r), (0, 0)) if eje == 0 else ((0, 0), (r, r))
        v = sliding_window_view(np.pad(a, pad, mode="edge"), 2 * r + 1, axis=eje)
        a = v.max(-1) if op == "max" else v.min(-1)
    return a


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def guiado(guia, p, r, eps):
    mI = np.stack([caja(guia[..., i], r) for i in range(3)], -1)
    mp = caja(p, r)
    cov = np.stack([caja(guia[..., i] * p, r) - mI[..., i] * mp for i in range(3)], -1)
    sig = np.empty((H, W, 3, 3), np.float32)
    for i in range(3):
        for j in range(i, 3):
            v = caja(guia[..., i] * guia[..., j], r) - mI[..., i] * mI[..., j]
            sig[..., i, j] = v
            sig[..., j, i] = v
    sig += np.eye(3, dtype=np.float32) * eps
    a = np.linalg.solve(sig, cov[..., None])[..., 0]
    b = mp - (a * mI).sum(-1)
    ma = np.stack([caja(a[..., i], r) for i in range(3)], -1)
    return (ma * guia).sum(-1) + caja(b, r)


def empujar_tirar(rgb, peso):
    niveles = [(rgb * peso[..., None], peso)]
    while min(niveles[-1][1].shape) > 2:
        c, w = niveles[-1]
        h, a = w.shape
        c = np.pad(c, ((0, h % 2), (0, a % 2), (0, 0)), mode="edge")
        w = np.pad(w, ((0, h % 2), (0, a % 2)), mode="edge")
        c2 = c[0::2, 0::2] + c[1::2, 0::2] + c[0::2, 1::2] + c[1::2, 1::2]
        w2 = w[0::2, 0::2] + w[1::2, 0::2] + w[0::2, 1::2] + w[1::2, 1::2]
        s = np.maximum(w2, 1.0)
        niveles.append((c2 / s[..., None], np.minimum(w2, 1.0)))
    c, w = niveles[-1]
    col = c / np.maximum(w, 1e-6)[..., None]
    for c, w in reversed(niveles[:-1]):
        h, a = w.shape
        arriba = np.repeat(np.repeat(col, 2, 0), 2, 1)[:h, :a]
        arriba = np.stack([caja(arriba[..., i], 1) for i in range(3)], -1)
        col = c + arriba * (1 - w)[..., None]
    return col


# --- Contornos trazados a mano sobre la referencia (coordenadas en píxeles de 1672x941) ---
CUERPO = [
    # pico, borde superior
    (287, 146), (293, 141), (302, 137), (330, 133), (362, 132), (402, 134), (450, 141), (494, 148), (526, 154), (542, 150),
    # frente y coronilla
    (558, 141), (574, 134), (590, 127), (610, 121), (630, 117), (650, 115), (670, 114), (694, 118), (710, 126),
    (730, 135), (750, 149), (766, 159), (776, 171), (782, 188), (790, 202), (794, 214), (798, 228), (802, 241),
    (810, 254), (819, 267), (831, 279), (850, 289), (872, 298),
    # corte interior bajo el ala cercana: ceñido a la raíz, para que no quede un doble al aletear
    (906, 328), (948, 376), (990, 434), (1022, 478), (1006, 501),
    # cola, borde superior
    (1013, 513), (1029, 536), (1048, 555), (1061, 576), (1073, 596), (1089, 615), (1112, 635), (1136, 656),
    (1160, 684), (1188, 719), (1196, 736), (1216, 759), (1241, 784), (1251, 796), (1241, 815), (1253, 836), (1259, 853),
    # puntas de la cola
    (1241, 849), (1217, 837), (1227, 856), (1220, 862), (1192, 852), (1172, 848), (1180, 862), (1177, 873),
    (1144, 861), (1120, 853), (1116, 866), (1110, 877), (1095, 879), (1078, 868), (1062, 857), (1047, 848),
    (1031, 832), (1016, 821), (1011, 831), (999, 824), (988, 801), (975, 789), (971, 803), (958, 800),
    (943, 779), (931, 751), (923, 720), (912, 688), (907, 660),
    # vientre y patas
    (900, 642), (884, 624), (874, 606), (868, 613), (874, 628), (883, 645), (881, 656), (866, 658), (877, 665),
    (871, 675), (853, 673), (840, 660), (832, 642), (834, 622), (827, 627), (829, 645), (815, 655), (827, 664),
    (819, 673), (800, 671), (787, 660), (776, 641), (775, 618), (780, 604),
    # pecho y garganta
    (763, 592), (747, 580), (727, 564), (700, 537), (672, 509), (652, 477), (639, 452), (628, 421), (620, 392),
    (615, 365), (604, 334), (595, 312), (586, 291), (574, 268), (562, 248), (554, 231), (545, 215), (526, 200),
    # pico, borde inferior
    (517, 192), (505, 186), (478, 176), (438, 167), (390, 159), (350, 153), (315, 150), (296, 148),
]

ALA_CERCA = [
    # borde de ataque
    (838, 306), (860, 297), (882, 289), (927, 271), (971, 246), (1010, 225), (1049, 209), (1093, 184),
    (1149, 153), (1204, 128), (1249, 107), (1288, 90), (1343, 70), (1399, 54), (1454, 44), (1510, 40),
    (1550, 39), (1583, 43), (1595, 52),
    # puntas de las remeras
    (1589, 65), (1571, 74), (1538, 77), (1507, 82), (1517, 90), (1553, 98), (1558, 109), (1542, 123),
    (1527, 132), (1480, 145), (1502, 158), (1506, 168), (1492, 182), (1471, 190), (1428, 198), (1453, 206),
    (1456, 215), (1436, 232), (1416, 240), (1390, 243), (1404, 251), (1400, 260), (1377, 274), (1349, 282),
    (1334, 288), (1343, 298), (1333, 310), (1310, 325), (1272, 329), (1286, 338), (1280, 349), (1254, 363),
    (1222, 364), (1225, 376), (1204, 390), (1178, 392), (1180, 404), (1160, 413), (1143, 413), (1143, 421),
    (1127, 432), (1104, 435), (1099, 449), (1077, 457), (1063, 454), (1063, 465), (1049, 479), (1027, 482),
    (1021, 496), (1004, 499), (999, 510),
    # raíz sobre el hombro
    (975, 492), (935, 468), (895, 430), (856, 388), (828, 352), (828, 322),
]

ALA_LEJOS = [
    (814, 262), (817, 249), (825, 224), (843, 186), (861, 151), (883, 118), (911, 85), (944, 62), (978, 50),
    (1011, 47), (1050, 53), (1073, 66), (1076, 82), (1062, 96), (1076, 109), (1080, 124), (1063, 139),
    (1077, 159), (1071, 178), (1051, 188), (1066, 193), (1056, 207), (1040, 215),
    (990, 270), (920, 305), (862, 310), (835, 290),
]

r_cuerpo, r_cerca, r_lejos = raster(CUERPO), raster(ALA_CERCA), raster(ALA_LEJOS)
union = np.maximum(np.maximum(r_cuerpo, r_cerca), r_lejos)

# Borde: se ajusta a los cantos de la imagen solo en una franja estrecha alrededor del contorno.
q = np.clip(guiado(img, union, 7, 6e-4), 0, 1)
franja = caja(union, 5)
en_franja = suave(0.0, 0.08, franja) * (1 - suave(0.92, 1.0, franja))
alfa = union * (1 - en_franja) + (0.45 * union + 0.55 * suave(0.12, 0.88, q)) * en_franja
alfa = np.clip(alfa, 0, 1)


def region(r, dil=4, blur=2):
    return np.clip(gauss(extremo(r, dil, "max"), blur) * 1.15, 0, 1)


a_cuerpo = alfa * region(r_cuerpo)
a_cerca = alfa * region(r_cerca, 4, 3)

# Ala lejana: parte visible más una prolongación escondida bajo el cuerpo y el ala cercana.
a_lejos_vis = alfa * region(r_lejos, 4, 2) * (1 - suave(0.2, 0.8, r_cerca)) * (1 - suave(0.2, 0.8, r_cuerpo))
semilla = (a_lejos_vis > 0.85).astype(np.float32)
tapado = (np.maximum(r_cerca, r_cuerpo) > 0.6).astype(np.float32)
prolonga = extremo(semilla, 34, "max") * tapado
relleno = empujar_tirar(img, semilla)
a_lejos = np.clip(np.maximum(a_lejos_vis, gauss(prolonga, 4)), 0, 1)
rgb_lejos = np.where((a_lejos_vis > 0.6)[..., None], img, relleno)


def recortar(nombre, rgb, a, margen=30):
    ys, xs = np.nonzero(a > 0.02)
    x0, x1 = max(xs.min() - margen, 0), min(xs.max() + margen + 1, W)
    y0, y1 = max(ys.min() - margen, 0), min(ys.max() + margen + 1, H)
    # Se extiende el color bajo la transparencia para que el filtrado no oscurezca el canto.
    base = empujar_tirar(rgb, (a > 0.5).astype(np.float32))
    col = np.where((a > 0.02)[..., None], rgb, base)
    png(f"{SAL}/{nombre}.png", np.dstack([col, a])[y0:y1, x0:x1])
    return {"x": int(x0), "y": int(y0), "w": int(x1 - x0), "h": int(y1 - y0)}


meta = {"ancho": W, "alto": H}
meta["cuerpo"] = recortar("cuerpo", img, a_cuerpo)
meta["alaCerca"] = recortar("ala_cerca", img, a_cerca)
meta["alaLejos"] = recortar("ala_lejos", rgb_lejos, a_lejos)

# --- Fondo: se rellena el hueco del ave y se retiran los trazos finos (los hilos serán 3D en vivo) ---
hueco = extremo((alfa > 0.04).astype(np.float32), 16, "max")
fondo = empujar_tirar(img, 1 - hueco)
medio = fondo[::2, ::2]
abierto = extremo(extremo(medio, 11, "min"), 11, "max")
abierto = np.repeat(np.repeat(abierto, 2, 0), 2, 1)[:H, :W]
limpio = gauss(abierto, 14)
halo = gauss(fondo, 22)
final = np.clip(limpio * 0.8 + halo * 0.2, 0, 1)
rng = np.random.default_rng(7)
final = np.clip(final + (rng.random((H, W, 1)) - 0.5) / 255 * 1.6, 0, 1)
png(f"{SAL}/fondo.png", final.astype(np.float32))

# Comprobaciones visuales: recorte sobre magenta y recomposición sobre el fondo limpio.
magenta = np.zeros((H, W, 3), np.float32) + np.array([1.0, 0.0, 0.8], np.float32)
comp = magenta
for rgb, a in ((rgb_lejos, a_lejos), (img, a_cuerpo), (img, a_cerca)):
    comp = comp * (1 - a[..., None]) + rgb * a[..., None]
png(f"{SAL}/control_magenta.png", comp)
comp = final
for rgb, a in ((rgb_lejos, a_lejos), (img, a_cuerpo), (img, a_cerca)):
    comp = comp * (1 - a[..., None]) + rgb * a[..., None]
png(f"{SAL}/control_recompuesto.png", comp.astype(np.float32))

with open(f"{SAL}/capas.json", "w") as f:
    json.dump(meta, f)
print(json.dumps(meta))
