# Capas PROVISIONALES de cada momento, sacadas de las referencias del fundador, para poder recorrer
# la página mientras llegan las entregas en 4K. Borra el texto y el logotipo que la lámina del
# ecosistema trae pintados. Solo numpy, biblioteca estándar y ffmpeg.
#
# En la jaula:  blender -b --factory-startup --offline-mode --python-exit-code 1 -P <este guion> -- \
#                 <carpeta de referencias> <salida: local/provisional> <local/ de viabilidad>
import os
import shutil
import subprocess
import sys

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

REF, SAL, VIAB = sys.argv[sys.argv.index("--") + 1:][:3]
W, H = 1672, 941


def ffmpeg(args, entrada=None):
    return subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], input=entrada, capture_output=True, check=True).stdout


def leer(ruta):
    crudo = ffmpeg(["-i", ruta, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return np.frombuffer(crudo, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0


def bytes8(a):
    return np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8).tobytes()


def escalar(a, w, h, extra=""):
    ih, iw = a.shape[:2]
    crudo = ffmpeg(["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{iw}x{ih}", "-i", "-",
                    "-vf", f"scale={w}:{h}:flags=lanczos{extra}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], bytes8(a))
    return np.frombuffer(crudo, np.uint8).reshape(h, w, 3).astype(np.float32) / 255.0


def webp(ruta, a, calidad=86):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    h, w, c = a.shape
    ffmpeg(["-f", "rawvideo", "-pix_fmt", "rgba" if c == 4 else "rgb24", "-s", f"{w}x{h}", "-i", "-",
            "-c:v", "libwebp", "-quality", str(calidad), "-pix_fmt", "yuva420p" if c == 4 else "yuv420p", ruta], bytes8(a))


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


def dilatar(a, r):
    for eje in (0, 1):
        pad = ((r, r), (0, 0)) if eje == 0 else ((0, 0), (r, r))
        a = sliding_window_view(np.pad(a, pad, mode="edge"), 2 * r + 1, axis=eje).max(-1)
    return a


def empujar_tirar(rgb, peso):
    niveles = [(rgb * peso[..., None], peso)]
    while min(niveles[-1][1].shape) > 2:
        c, w = niveles[-1]
        h, a = w.shape
        c = np.pad(c, ((0, h % 2), (0, a % 2), (0, 0)), mode="edge")
        w = np.pad(w, ((0, h % 2), (0, a % 2)), mode="edge")
        c2 = c[0::2, 0::2] + c[1::2, 0::2] + c[0::2, 1::2] + c[1::2, 1::2]
        w2 = w[0::2, 0::2] + w[1::2, 0::2] + w[0::2, 1::2] + w[1::2, 1::2]
        niveles.append((c2 / np.maximum(w2, 1.0)[..., None], np.minimum(w2, 1.0)))
    c, w = niveles[-1]
    col = c / np.maximum(w, 1e-6)[..., None]
    for c, w in reversed(niveles[:-1]):
        h, a = w.shape
        arriba = np.repeat(np.repeat(col, 2, 0), 2, 1)[:h, :a]
        arriba = np.stack([caja(arriba[..., i], 1) for i in range(3)], -1)
        col = c + arriba * (1 - w)[..., None]
    return col


def suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def pluma(w, h, izq, der, arriba, abajo):
    """Máscara que se desvanece hacia los bordes (fracciones del ancho y del alto)."""
    x = (np.arange(w) + 0.5) / w
    y = (np.arange(h) + 0.5) / h
    mx = suave(0, max(izq, 1e-3), x) * suave(0, max(der, 1e-3), 1 - x)
    my = suave(0, max(arriba, 1e-3), y) * suave(0, max(abajo, 1e-3), 1 - y)
    return (my[:, None] * mx[None, :]).astype(np.float32)


def recorte(img, x, y, w, h):
    return img[y:y + h, x:x + w]


def desenfocado(a, w, h, radio=9, brillo=0.7):
    """Fondo de aire: el mismo lugar muy desenfocado y más oscuro."""
    chico = escalar(a, w, h)
    return np.clip(gauss(chico, radio) * brillo, 0, 1)


# ---------- la lámina del ecosistema sin su texto ni su logotipo ----------
eco = leer(f"{REF}/04-ecosistema.jpg")
claro = eco.max(-1)
texto = np.zeros((H, W), np.float32)
for x0, y0, x1, y1 in ((64, 16, 376, 110), (1044, 42, 1618, 84), (80, 594, 746, 680), (82, 676, 672, 746)):
    zona = claro[y0:y1, x0:x1]
    texto[y0:y1, x0:x1] = (zona > max(0.34, float(np.median(zona)) + 0.16)).astype(np.float32)
texto = dilatar(texto, 5)
relleno = empujar_tirar(eco, 1 - texto)
rng = np.random.default_rng(7)
relleno = relleno + (rng.random((H, W, 1)).astype(np.float32) - 0.5) / 60
mezcla = np.clip(gauss(texto, 2) * 1.4, 0, 1)[..., None]
eco = np.clip(eco * (1 - mezcla) + relleno * mezcla, 0, 1).astype(np.float32)

# ---------- ecosistema ----------
webp(f"{SAL}/ecosistema/fondo-16x9-640.webp", desenfocado(eco, 640, 360, 7, 0.75), 82)
webp(f"{SAL}/ecosistema/sujeto-16x9-1672.webp", np.dstack([eco, pluma(W, H, 0.04, 0.04, 0.06, 0.08)]), 88)

# Vertical recompuesto: el ave arriba, los tres lugares debajo.
lienzo = np.zeros((1920, 1080, 3), np.float32)
alfa = np.zeros((1920, 1080), np.float32)
for (x, y, w, h), arriba, bordes in (((96, 56, 760, 500), 170, (0.12, 0.14, 0.16, 0.16)), ((700, 130, 972, 790), 760, (0.10, 0.06, 0.16, 0.14))):
    alto = int(round(1080 * h / w))
    parte = escalar(recorte(eco, x, y, w, h), 1080, alto, ",unsharp=5:5:0.4")
    m = pluma(1080, alto, *bordes)
    a = m[..., None]
    lienzo[arriba:arriba + alto] = lienzo[arriba:arriba + alto] * (1 - a) + parte * a
    alfa[arriba:arriba + alto] = alfa[arriba:arriba + alto] + m * (1 - alfa[arriba:arriba + alto])
# lienzo quedó premultiplicado por la máscara: se divide para guardar el color limpio
color = np.clip(lienzo / np.maximum(alfa, 0.02)[..., None], 0, 1)
webp(f"{SAL}/ecosistema/sujeto-9x16-1080.webp", np.dstack([color, alfa]), 88)
webp(f"{SAL}/ecosistema/fondo-9x16-360.webp", desenfocado(recorte(eco, 760, 0, 529, 941), 360, 640, 9, 0.7), 82)

# ---------- los tres mundos: (recorte horizontal, recorte vertical) dentro de la lámina ----------
MUNDOS = {
    "gastro": ((640, 420, 896, 504), (752, 372, 560, 548)),
    "travel": ((700, 95, 640, 360), (822, 92, 400, 420)),
    "operis": ((1072, 222, 600, 338), (1188, 196, 484, 410)),
}
# Lo que se cuela de otro sitio dentro de un recorte. El pico del ave en Travel se rellena; la casa
# de Travel en la esquina de Operis es demasiado grande para rellenarla, así que esa esquina del
# sujeto se desvanece y deja ver el fondo desenfocado.
SOBRA = {"travel": [(676, 188, 838, 282)]}
ESQUINA = {"operis": (0.24, 0.36)}


def sin_esquina(mascara, radios):
    if not radios:
        return mascara
    h, w = mascara.shape
    x = (np.arange(w) + 0.5) / w / radios[0]
    y = (np.arange(h) + 0.5) / h / radios[1]
    return (mascara * suave(0.65, 1.35, np.sqrt(x[None, :] ** 2 + y[:, None] ** 2))).astype(np.float32)



def sin_sobras(img, zonas):
    if not zonas:
        return img
    m = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in zonas:
        m[y0:y1, x0:x1] = 1
    m = np.clip(gauss(dilatar(m, 8), 5) * 1.2, 0, 1)
    lleno = empujar_tirar(img, (m < 0.02).astype(np.float32))
    return np.clip(img * (1 - m[..., None]) + lleno * m[..., None], 0, 1).astype(np.float32)


for nombre, (horizontal, vertical) in MUNDOS.items():
    limpio = sin_sobras(eco, SOBRA.get(nombre))
    h16 = recorte(limpio, *horizontal)
    nitido = escalar(h16, 1760, 990, ",unsharp=5:5:0.3")
    mascara = sin_esquina(pluma(1760, 990, 0.14, 0.14, 0.2, 0.16), ESQUINA.get(nombre))
    webp(f"{SAL}/{nombre}/sujeto-16x9-1760.webp", np.dstack([nitido, mascara]), 86)
    webp(f"{SAL}/{nombre}/fondo-16x9-640.webp", desenfocado(h16, 640, 360, 10, 0.72), 82)

    x, y, w, h = vertical
    alto = int(round(1080 * h / w))
    parte = escalar(recorte(limpio, x, y, w, h), 1080, alto, ",unsharp=5:5:0.3")
    sujeto = np.zeros((1920, 1080, 4), np.float32)
    arriba = max(0, min(1920 - alto, int(1920 * 0.47 - alto / 2)))
    sujeto[arriba:arriba + alto, :, :3] = parte
    sujeto[arriba:arriba + alto, :, 3] = pluma(1080, alto, 0.07, 0.07, 0.24, 0.2)
    webp(f"{SAL}/{nombre}/sujeto-9x16-1080.webp", sujeto, 86)
    webp(f"{SAL}/{nombre}/fondo-9x16-360.webp", desenfocado(recorte(limpio, x, y, w, h), 360, 640, 11, 0.68), 82)

# ---------- apertura: las capas del híbrido ----------
os.makedirs(f"{SAL}/apertura", exist_ok=True)
for origen, destino in (("cuerpo.webp", "cuerpo.webp"), ("ala_cerca.webp", "ala_cerca.webp"),
                        ("ala_lejos.webp", "ala_lejos.webp"), ("fondo.webp", "fondo-16x9-1254.webp")):
    shutil.copyfile(f"{VIAB}/{origen}", f"{SAL}/apertura/{destino}")

for raiz, _, archivos in os.walk(SAL):
    for a in sorted(archivos):
        print(f"{os.path.relpath(os.path.join(raiz, a), SAL)}  {os.path.getsize(os.path.join(raiz, a))}")
