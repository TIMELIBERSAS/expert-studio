"""ES-0038 · secuencia prerenderizada del colibrí para la página híbrida (color con alfa + normales).

Uso (dentro de la jaula):
  blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/criaturas/c/hibrido/secuencia.py -- \
      [ave=u|a1] [modo=bucle|giro|vuelo|revelacion] [n=32] [tam=512] [muestras=64] [desde=0] [hasta=n] [cols=8]
      [az0=-30] [az1=30] [rehacer=0|1] [hoja=0|1] [modelo=<carpeta de colibri.py>] [sal=<sufijo>] [q=82]

  ave=u       modelo unificado de ES-0036 (criatura-b), cargado por colibri.construir(); luces por colibri.luces()
  ave=a1      modelo de criatura-a
  modo=bucle  suspensión con micro-movimiento (alas, cola, cabeza), cámara fija; el fotograma es el tiempo
  modo=giro   pose fija, la cámara orbita el ave de az0 a az1 (grados respecto a la vista de tres cuartos)
  modo=vuelo  estado «vuelo» con desenfoque de movimiento real de las alas (solo ave=u); bucle corto
  modo=revelacion  la suspensión del bucle iluminada solo a contraluz (solo ave=u); el fotograma k tiene la pose del
              fotograma k·(32/n) del bucle
  sal=-sitio  escribe en cuadros-sitio/ y hojas-sitio/ en vez de cuadros/ y hojas/;  q: calidad WebP
  hoja=1      no renderiza: monta las hojas de sprites (PNG y WebP a 1, 3/4 y 1/2 del tamaño) y el manifiesto

Reanudable: los fotogramas que ya existen se saltan (rehacer=1 los repite) y una secuencia reanudada conserva el
encuadre de su primera ejecución. Los modelos se importan; no se copian ni se modifican.
El ave se gira a la vista de tres cuartos de las láminas (rz = -34°) con la cámara en -Y, que es la disposición para
la que están pensadas sus luces; en el giro las luces quedan fijas en el mundo y orbita la cámara.
"""
import json
import math
import os
import sys
import time

import bpy
import numpy as np

# Dependencias (no están en esta rama; ver LEEME.md, «Dependencias en la jaula»):
#   criatura_comun  siempre: escena, cámara, luces de área, render y lectura de imágenes
#   conceptos_a     solo con ave=a1 (este guion); con ave=u lo importa colibri.py por su cuenta
#   colibri         solo con ave=u
sys.path.insert(0, "/work/criaturas/a")
import criatura_comun as cc  # noqa: E402

A = dict(ave="u", modo="bucle", n="32", tam="512", muestras="64", desde="0", hasta="", hoja="0", cols="8",
         az0="-30", az1="30", rehacer="0", modelo="/work/criaturas/c/hibrido/modelo-r3", sal="", q="82")
for a in sys.argv[sys.argv.index("--") + 1:]:
    k, v = a.split("=", 1)
    if k not in A:
        raise SystemExit(f"parámetro desconocido: {k}")
    A[k] = v
MODO, N, TAM, MUESTRAS, COLS = A["modo"], int(A["n"]), int(A["tam"]), int(A["muestras"]), int(A["cols"])
DESDE, HASTA = int(A["desde"]), int(A["hasta"] or A["n"])
BASE = "/work/criaturas/c/hibrido"
DIRC = f"{BASE}/cuadros{A['sal']}/{A['ave']}-{MODO}-{TAM}"     # sal=-sitio → cuadros-sitio/ y hojas-sitio/
DIRH = f"{BASE}/hojas{A['sal']}"
N_BUCLE = 32                                                   # la revelación toma sus poses del bucle de 32
RZ, EL, ALTO_LUZ, EXPO = -34.0, 3.0, 0.30, 0.28      # los de la vista «trescuartos» de las láminas
NOCHE, ROSA = (0.0026, 0.0048, 0.018), (1.0, 0.70, 0.66)
rad = math.radians

UNI = A["ave"] == "u"
if UNI:
    # copia congelada de la ronda 3 de criatura-b (la dejó el orquestador): el original cambia mientras se renderiza
    # y metería un salto entre fotogramas. modelo=<carpeta> permite apuntar a otra versión cuando esté cerrada.
    sys.path.insert(0, A["modelo"])
    import colibri  # noqa: E402
    print("MODELO", colibri.__file__)
elif A["ave"] == "a1":
    import conceptos_a as ca  # noqa: E402
else:
    raise SystemExit("ave: a1 (criatura-a) o u (unificado)")
if MODO not in ("bucle", "giro", "vuelo", "revelacion") or (MODO in ("vuelo", "revelacion") and not UNI):
    raise SystemExit("modo: bucle, giro, vuelo o revelacion (los dos últimos solo con ave=u)")
if MODO == "revelacion" and N_BUCLE % N:
    raise SystemExit("revelacion: n debe dividir a 32 (8 o 16)")
ESTADO = "vuelo" if MODO == "vuelo" else "reposo"


def base():
    return colibri.parametros(ESTADO) if UNI else ca.pose(ca.BASE[1](), "reposo")


def materiales():
    return colibri.materiales("optico") if UNI else ca.mats_natural("optico")


def construir(p, mats, nombre):
    if UNI:
        raiz = colibri.construir(estado=ESTADO, p=p, mats=mats, nombre=nombre)[0]
    else:
        raiz = cc.construir(p, mats, nombre)[0]
    raiz.rotation_euler = (0, 0, rad(RZ))
    bpy.context.view_layer.update()
    return raiz


def borrar(raiz):
    for o in list(raiz.children_recursive):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.objects.remove(raiz)


def parametros(i):
    """Pose y azimut de cámara (relativo a la vista de tres cuartos) del fotograma i."""
    p = base()
    if MODO == "giro":
        f = i / max(1, N - 1)
        return p, float(A["az0"]) + (float(A["az1"]) - float(A["az0"])) * f
    # revelación: el fotograma k tiene exactamente la pose del fotograma k·(32/n) del bucle, así funden sin doble contorno
    f = 2 * math.pi * (i * (N_BUCLE // N) / N_BUCLE if MODO == "revelacion" else i / N)
    s, c = math.sin(f), math.cos(f)
    if MODO == "vuelo":   # las alas las mueve el desenfoque; aquí solo respiran cuerpo, cabeza y cola
        return dict(p, cabeceo=p["cabeceo"] + 1.5 * c, ang_cabeza=p["ang_cabeza"] + 2.0 * s,
                      ang_pico=p["ang_pico"] + 1.5 * s, cola_abanico=p["cola_abanico"] + 4 * math.sin(f + 1.0),
                      cola_cabeceo=p["cola_cabeceo"] + 3 * math.sin(f + 2.0)), 0.0
    return dict(p,
                  cabeceo=p["cabeceo"] + 1.5 * c, ang_cabeza=p["ang_cabeza"] + 2.5 * s, ang_pico=p["ang_pico"] + 2.0 * s,
                  alas=[dict(e=50 + 12 * s, b=-14 + 6 * c, p=16 + 8 * c, arco=0.12 + 0.04 * s, torsion=12 + 5 * c,
                             de=-8, db=8)],
                  cola_abanico=72 + 8 * math.sin(f + 1.0), cola_cabeceo=20 + 4 * math.sin(f + 2.0)), 0.0


def vertices(raiz):
    """Vértices en coordenadas de mundo (el ave ya está girada; en vuelo las alas son objetos propios)."""
    out = []
    for o in raiz.children_recursive:
        if o.type == "MESH" and len(o.data.vertices):
            v = np.empty(len(o.data.vertices) * 3)
            o.data.vertices.foreach_get("co", v)
            M = np.array(o.matrix_world)
            out.append(v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    return np.vstack(out)


def encuadre(V, azs, margen):
    lo, hi = V.min(0), V.max(0)
    c = (lo + hi) / 2
    m = 0.0
    for az in azs:
        r = np.array([math.cos(rad(az)), math.sin(rad(az)), 0.0])   # derecha de pantalla; arriba es +Z
        m = max(m, np.abs((V - c) @ r).max(), np.abs((V - c)[:, 2]).max())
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


_luces = []
CONTRA = dict(borde=2.0, filo_alas=3.0, filo_cola=1.0, relleno=0.06)   # factor por luz en la revelación; el resto, apagadas


def luces(cen, raiz, cam):
    """Se rehacen en cada fotograma: las del modelo unificado van enlazadas a objetos del ave recién construida."""
    for o in _luces:
        d = o.data
        bpy.data.objects.remove(o)
        bpy.data.lights.remove(d)
    for col in list(bpy.data.collections):
        if col.name.startswith(("solo_alas", "solo_cola")):
            bpy.data.collections.remove(col)
    _luces.clear()
    if UNI:
        _luces.extend(colibri.luces(tuple(cen), ALTO_LUZ, raiz=raiz, cam=cam, mira=tuple(cen)))
        if MODO == "revelacion":   # solo contraluz: silueta oscura con filo rosado; un resto de relleno frío para que no sea negro plano
            for o in _luces:
                o.data.energy *= CONTRA.get(o.name.split(".")[0], 0.0)
            # contraluz alto desde detrás y del lado de la cola: dibuja el filo de coronilla, nuca y dorso
            c0, k0 = np.array([cen[0], 0.0, cen[2]]), 1.3
            _luces.append(cc.area("contra_alto", tuple(c0 + np.array([-0.5, 1.7, 1.0]) * k0), tuple(c0),
                                  160 * k0 * k0, 0.4 * k0, ROSA))
        return
    c, k = np.array([cen[0], 0.0, cen[2]]), 1.3
    for nombre, v, pot, tam, col in (("principal", (-1.25, -1.0, 0.30), 50, 0.9, (1.0, 0.97, 0.94)),
                                     ("borde", (0.9, 1.5, 0.75), 250, 0.5, ROSA),
                                     ("relleno", (0.6, -1.4, -0.9), 5, 1.6, (0.5, 0.65, 1.0))):
        _luces.append(cc.area(nombre, tuple(c + np.array(v) * k), tuple(c), pot * k * k, tam * k, col))


def renderizar():
    os.makedirs(DIRC, exist_ok=True)
    sc = cc.limpiar(res=(TAM, TAM), muestras=MUESTRAS, transparente=True)
    sc.render.image_settings.color_mode = "RGBA"
    cc.mundo(NOCHE, 1.0)
    mats = materiales()
    mnor = mat_normales()
    # encuadre fijo para toda la secuencia, desde la pose de referencia
    ref = construir(base(), mats, "ref")
    azs = [parametros(i)[1] for i in range(N)] if MODO == "giro" else [0.0]
    cen, F = encuadre(vertices(ref), azs, {"bucle": 1.16, "revelacion": 1.16, "giro": 1.14, "vuelo": 1.10}[MODO])
    borrar(ref)
    if os.path.exists(f"{DIRC}/encuadre.json") and DESDE > 0:
        with open(f"{DIRC}/encuadre.json") as f:
            previo = json.load(f)
        if np.abs(np.array(previo["centro"]) - cen).max() > 1e-4 or abs(previo["ancho"] - F) > 1e-4:
            print("AVISO: el modelo cambió desde el primer fotograma; se mantiene el encuadre guardado")
        cen, F = np.array(previo["centro"]), previo["ancho"]
    d = F * 85 / 36 + 0.6
    lente = 85 * d / (d - 0.6)
    print(f"ENCUADRE centro={cen.round(4).tolist()} ancho={F:.4f} distancia={d:.4f} lente={lente:.2f}")
    with open(f"{DIRC}/encuadre.json", "w") as f:
        json.dump(dict(centro=cen.tolist(), ancho=F, distancia=d, lente=lente, elevacion=EL, rz=RZ,
                       az=[parametros(i)[1] for i in range(N)]), f)
    cam, vl = None, bpy.context.view_layer
    for i in range(DESDE, min(HASTA, N)):
        rc, rn = f"{DIRC}/c-{i:03d}.png", f"{DIRC}/n-{i:03d}.png"
        if os.path.exists(rc) and os.path.exists(rn) and A["rehacer"] != "1":
            continue
        t0 = time.time()
        p, az = parametros(i)
        raiz = construir(p, mats, "ave")
        if MODO == "vuelo":
            colibri.desenfoque()
        if cam is not None:
            bpy.data.objects.remove(cam)
        e, a = rad(EL), rad(az)
        pos = cen + d * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
        cam = cc.camara(tuple(pos), tuple(cen), lente=lente)
        luces(cen, raiz, cam)
        t1 = time.time()
        vl.material_override = None
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.exposure = EXPO if UNI else 0.0
        sc.cycles.samples, sc.cycles.use_denoising = MUESTRAS, True
        cc.render(rc)
        t2 = time.time()
        vl.material_override = mnor
        sc.view_settings.view_transform = "Raw"
        sc.view_settings.exposure = 0.0
        sc.cycles.samples, sc.cycles.use_denoising = 6, False
        cc.render(rn)
        vl.material_override = None
        borrar(raiz)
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
    if MODO == "giro":       # 0 = perfil derecho puro, 90 = de frente
        man["angulos_desde_perfil"] = [round(-RZ + a, 3) for a in enc["az"]]
    if MODO == "revelacion":  # fotograma del bucle con la misma pose que cada fotograma de la revelación
        man["fotograma_del_bucle"] = [i * (N_BUCLE // N) for i in range(N)]
    Q = int(A["q"])
    for etiqueta, sube, baja in (("entera", 1, 1), ("media", 3, 4), ("mitad", 1, 2)):
        c_, n_, tam = monta(fc, sube, baja), monta(fn, sube, baja), TAM * sube // baja
        v = dict(lado=tam, hoja=[c_.shape[1], c_.shape[0]], archivos={})
        for clave, arr, fmt, ext, q, alfa, esp in (
                ("color_webp", c_, "WEBP", "webp", Q, True, "sRGB"),
                ("color_png", c_, "PNG", "png", 90, True, "sRGB"),
                ("normales_webp", n_, "WEBP", "webp", Q, False, "Non-Color"),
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
