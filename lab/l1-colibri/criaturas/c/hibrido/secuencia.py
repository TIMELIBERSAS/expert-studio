"""ES-0038 · secuencia prerenderizada del colibrí para la página híbrida (color con alfa + normales).

Uso (dentro de la jaula):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/c/hibrido/secuencia.py -- \
      [ave=a1] [modo=bucle|giro] [n=24] [tam=384] [muestras=24] [desde=0] [hasta=n] [hoja=0|1] [cols=6]

  modo=bucle  suspensión con micro-movimiento (alas, cola, cabeza), cámara fija; el fotograma es el tiempo
  modo=giro   pose fija, la cámara orbita el ave de az0 a az1; el fotograma es el ángulo
  hoja=1      no renderiza: monta las hojas de sprites (PNG y WebP, tamaño entero y mitad) y el manifiesto

Reanudable: los fotogramas que ya existen se saltan. Cada ejecución cabe en --tiempo 600 eligiendo desde/hasta.
El ave «a1» es el modelo de criatura-a (se importa, no se copia ni se modifica).
Luces fijas en el mundo (principal lateral, contraluz rosado, relleno mínimo); sin emisión; película transparente.
"""
import json
import math
import os
import sys
import time

import bpy
import numpy as np

sys.path.insert(0, "/work/criaturas/a")
import criatura_comun as cc  # noqa: E402
import conceptos_a as ca  # noqa: E402

A = dict(ave="a1", modo="bucle", n="24", tam="384", muestras="24", desde="0", hasta="", hoja="0", cols="6",
         az0="4", az1="64", rehacer="0")
for a in sys.argv[sys.argv.index("--") + 1:]:
    k, v = a.split("=", 1)
    if k not in A:
        raise SystemExit(f"parámetro desconocido: {k}")
    A[k] = v
MODO, N, TAM, MUESTRAS, COLS = A["modo"], int(A["n"]), int(A["tam"]), int(A["muestras"]), int(A["cols"])
DESDE, HASTA = int(A["desde"]), int(A["hasta"] or A["n"])
BASE = "/work/criaturas/c/hibrido"
DIRC = f"{BASE}/cuadros/{A['ave']}-{MODO}-{TAM}"
DIRH = f"{BASE}/hojas"
AZ_REF, EL = 34.0, 3.0
NOCHE, ROSA = (0.0026, 0.0048, 0.018), (1.0, 0.70, 0.66)
rad = math.radians


UNI = A["ave"] == "u"          # «u»: modelo unificado de ES-0036 (criatura-b), cargado por su llamada
if UNI:
    sys.path.insert(0, "/work/criaturas/b/unificado")
    import colibri  # noqa: E402
elif A["ave"] != "a1":
    raise SystemExit("ave: a1 (criatura-a) o u (unificado)")


def base():
    return colibri.parametros("reposo") if UNI else ca.pose(ca.BASE[1](), "reposo")


def materiales():
    return colibri.materiales("optico") if UNI else ca.mats_natural("optico")


def construir(p, mats, nombre):
    if UNI:
        return colibri.construir(p=p, mats=mats, nombre=nombre)[0]
    return cc.construir(p, mats, nombre)[0]


def parametros(i):
    """Pose y azimut de cámara del fotograma i."""
    p = base()
    if MODO == "giro":
        f = i / max(1, N - 1)
        return p, float(A["az0"]) + (float(A["az1"]) - float(A["az0"])) * f
    f = 2 * math.pi * i / N
    s, c = math.sin(f), math.cos(f)
    p = ca.con(p,
               cabeceo=p["cabeceo"] + 1.5 * c, ang_cabeza=p["ang_cabeza"] + 2.5 * s, ang_pico=p["ang_pico"] + 2.0 * s,
               alas=[dict(e=50 + 12 * s, b=-14 + 6 * c, p=16 + 8 * c, arco=0.12 + 0.04 * s, torsion=12 + 5 * c,
                          de=-8, db=8)],
               cola_abanico=72 + 8 * math.sin(f + 1.0), cola_cabeceo=20 + 4 * math.sin(f + 2.0))
    return p, AZ_REF


def vertices(raiz):
    out = []
    for o in raiz.children:
        if o.type == "MESH":
            v = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", v)
            out.append(v.reshape(-1, 3))
    return np.vstack(out)


def ejes(az):
    """Cámara orbitando: derecha y arriba de pantalla para el azimut az (0 = cámara en -Y)."""
    return np.array([math.cos(rad(az)), math.sin(rad(az)), 0.0]), np.array([0.0, 0.0, 1.0])


def encuadre(V, azs, margen):
    lo, hi = V.min(0), V.max(0)
    c = (lo + hi) / 2
    m = 0.0
    for az in azs:
        r, u = ejes(az)
        m = max(m, np.abs((V - c) @ r).max(), np.abs((V - c) @ u).max())
    return c, 2 * m * margen


def mat_normales():
    m = bpy.data.materials.new("normales")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    g = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"
    ma = nt.nodes.new("ShaderNodeVectorMath")
    ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = (0.5, 0.5, 0.5)
    ma.inputs[2].default_value = (0.5, 0.5, 0.5)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(g.outputs["Normal"], vt.inputs[0])
    nt.links.new(vt.outputs[0], ma.inputs[0])
    nt.links.new(ma.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def luces(c, k=1.3):
    """Las de la hoja de personaje de criatura-a, giradas al azimut de referencia y fijas en el mundo."""
    a = rad(AZ_REF)

    def gira(v):
        return np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a), v[2]])

    if UNI:   # las de colibri.luces(): contraluz más bajo y un punto que solo se ve en reflejos (brillo del ojo)
        juego = (("principal", (-1.25, -1.0, 0.30), 38, 0.9, (1.0, 0.97, 0.94)),
                 ("borde", (1.0, 1.5, 0.18), 145, 0.5, (1.0, 0.68, 0.66)),
                 ("relleno", (0.6, -1.4, -0.9), 9, 1.6, (0.45, 0.6, 1.0)))
    else:
        juego = (("principal", (-1.25, -1.0, 0.30), 50, 0.9, (1.0, 0.97, 0.94)),
                 ("borde", (0.9, 1.5, 0.75), 250, 0.5, ROSA),
                 ("relleno", (0.6, -1.4, -0.9), 5, 1.6, (0.5, 0.65, 1.0)))
    for nombre, v, pot, tam, col in juego:
        cc.area(nombre, tuple(c + gira(v) * k), tuple(c), pot * k * k, tam * k, col)
    if UNI:
        o = cc.area("ojo", tuple(c + gira((-0.35, -1.9, 0.75))), tuple(c), 24, 0.16, (1.0, 0.98, 0.95))
        o.visible_diffuse = False


def renderizar():
    os.makedirs(DIRC, exist_ok=True)
    sc = cc.limpiar(res=(TAM, TAM), muestras=MUESTRAS, transparente=True)
    sc.render.image_settings.color_mode = "RGBA"
    cc.mundo(NOCHE, 1.0)
    mats = materiales()
    mnor = mat_normales()
    # encuadre fijo para toda la secuencia, desde la pose de referencia
    ref = construir(base(), mats, "ref")
    azs = [AZ_REF] if MODO == "bucle" else [parametros(i)[1] for i in range(N)]
    cen, F = encuadre(vertices(ref), azs, 1.16 if MODO == "bucle" else 1.05)
    cc.borrar(ref)
    if os.path.exists(f"{DIRC}/encuadre.json") and DESDE > 0:
        # una secuencia reanudada conserva su encuadre aunque el modelo importado haya cambiado entre ejecuciones
        with open(f"{DIRC}/encuadre.json") as f:
            previo = json.load(f)
        if np.abs(np.array(previo["centro"]) - cen).max() > 1e-4 or abs(previo["ancho"] - F) > 1e-4:
            print("AVISO: el modelo cambió desde el primer fotograma; se mantiene el encuadre guardado")
        cen, F = np.array(previo["centro"]), previo["ancho"]
    luces(cen)
    d = F * 85 / 36 + 0.6
    lente = 85 * d / (d - 0.6)
    print(f"ENCUADRE centro={cen.round(4).tolist()} ancho={F:.4f} distancia={d:.4f} lente={lente:.2f}")
    with open(f"{DIRC}/encuadre.json", "w") as f:
        json.dump(dict(centro=cen.tolist(), ancho=F, distancia=d, lente=lente, elevacion=EL, az_ref=AZ_REF,
                       az=[parametros(i)[1] for i in range(N)]), f)
    cam, vl = None, bpy.context.view_layer
    for i in range(DESDE, min(HASTA, N)):
        rc, rn = f"{DIRC}/c-{i:03d}.png", f"{DIRC}/n-{i:03d}.png"
        if os.path.exists(rc) and os.path.exists(rn) and A["rehacer"] != "1":
            continue
        t0 = time.time()
        p, az = parametros(i)
        raiz = construir(p, mats, "ave")
        if cam is not None:
            bpy.data.objects.remove(cam)
        e, a = rad(EL), rad(az)
        pos = cen + d * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
        cam = cc.camara(tuple(pos), tuple(cen), lente=lente)
        t1 = time.time()
        vl.material_override = None
        sc.view_settings.view_transform = "AgX"
        sc.cycles.samples, sc.cycles.use_denoising = MUESTRAS, True
        cc.render(rc)
        t2 = time.time()
        vl.material_override = mnor
        sc.view_settings.view_transform = "Raw"
        sc.cycles.samples, sc.cycles.use_denoising = 6, False
        cc.render(rn)
        vl.material_override = None
        cc.borrar(raiz)
        print(f"CUADRO {i} construir={t1 - t0:.1f}s color={t2 - t1:.1f}s normales={time.time() - t2:.1f}s")


def guarda(arr, ruta, fmt, calidad, alfa, espacio):
    h, w = arr.shape[:2]
    img = bpy.data.images.new("hoja", w, h, alpha=alfa)
    img.colorspace_settings.name = espacio
    img.alpha_mode = "STRAIGHT"
    px = np.ones((h, w, 4), dtype=np.float32)
    px[..., :arr.shape[2]] = np.clip(arr, 0, 1)
    if not alfa:
        px[..., 3] = 1
    img.pixels.foreach_set(px[::-1].ravel())
    img.filepath_raw = ruta
    img.file_format = fmt
    img.save(quality=calidad)
    bpy.data.images.remove(img)
    b = os.path.getsize(ruta)
    print("ESCRITO", ruta, b, "bytes")
    return b


def escala(a, sube, baja):
    """Remuestreo por áreas a tamaño·sube/baja, promediando en alfa premultiplicado (sin halo en el borde)."""
    if sube == baja:
        return a
    pm = a.copy()
    pm[..., :3] *= pm[..., 3:4]
    pm = pm.repeat(sube, axis=0).repeat(sube, axis=1)
    h, w = pm.shape[:2]
    pm = pm.reshape(h // baja, baja, w // baja, baja, 4).mean(axis=(1, 3))
    pm[..., :3] /= np.maximum(pm[..., 3:4], 1e-6)
    return pm


def hoja():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    os.makedirs(DIRH, exist_ok=True)
    filas = math.ceil(N / COLS)
    fc = [cc.leer(f"{DIRC}/c-{i:03d}.png") for i in range(N)]
    fn = [cc.leer(f"{DIRC}/n-{i:03d}.png") for i in range(N)]
    for n_ in fn:   # fuera de la silueta, la normal mira a cámara: el filtrado no arrastra negro al borde
        n_[..., :3] = n_[..., :3] * n_[..., 3:4] + np.array([0.5, 0.5, 0.0], dtype=np.float32) * (1 - n_[..., 3:4])
        n_[..., 3] = 1

    def monta(cuadros, sube, baja):
        t = TAM * sube // baja
        h = np.zeros((filas * t, COLS * t, 4), dtype=np.float32)
        for i, c in enumerate(cuadros):
            y, x = (i // COLS) * t, (i % COLS) * t
            h[y:y + t, x:x + t] = escala(c, sube, baja)
        return h

    nombre = f"{A['ave']}-{MODO}"
    with open(f"{DIRC}/encuadre.json") as f:
        enc = json.load(f)
    man = dict(ave=A["ave"], modo=MODO, fotogramas=N, columnas=COLS, filas=filas, encuadre=enc, variantes={})
    for etiqueta, sube, baja in (("entera", 1, 1), ("media", 3, 4), ("mitad", 1, 2)):
        c_, n_, tam = monta(fc, sube, baja), monta(fn, sube, baja), TAM * sube // baja
        v = dict(lado=tam, hoja=[c_.shape[1], c_.shape[0]], archivos={})
        for clave, arr, fmt, ext, q, alfa, esp in (
                ("color_webp", c_, "WEBP", "webp", 82, True, "sRGB"),
                ("color_png", c_, "PNG", "png", 90, True, "sRGB"),
                ("normales_webp", n_, "WEBP", "webp", 82, False, "Non-Color"),
                ("normales_png", n_, "PNG", "png", 90, False, "Non-Color")):
            r = f"{nombre}-{tam}-{clave.split('_')[0]}.{ext}"
            v["archivos"][clave] = dict(archivo=r, bytes=guarda(arr, f"{DIRH}/{r}", fmt, q, alfa, esp))
        man["variantes"][etiqueta] = v
    with open(f"{DIRH}/{nombre}.json", "w") as f:
        json.dump(man, f, indent=1)
    print("MANIFIESTO", json.dumps(man["variantes"]))


if A["hoja"] == "1":
    hoja()
else:
    renderizar()
