"""ES-0016 · lookdev L1 colibrí · módulo común.

Objeto sustituto (ovoide, lámina tipo pluma, tentáculo con ventosas), familias de
material sobre Principled BSDF, esquemas de luz, render Cycles en CPU y hojas de
contacto con numpy. Todo procedural: sin archivos externos. Rutas bajo /work.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

SALIDA = "/work/out"
TMP = "/work/tmp"

# Tokens de marca (solo lectura, packages/timeliber-marca/tokens/tokens.json)
AZUL_TINTA = "#0e1b58"
AZUL_VIVO = "#1245c8"
LIMA = "#c7f44d"
PIZARRA_HUNDIDA = "#0e1013"
TIZA = "#e2e8f2"
TIZA_APAGADA = "#a7b2c5"


def hex_srgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hex_lin(h, a=1.0):
    def f(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(f(c) for c in hex_srgb(h)) + (a,)


# ---------------------------------------------------------------- escena

def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 32
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.max_bounces = 8
    sc.cycles.transmission_bounces = 8
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0
    try:
        sc.cycles.use_denoising = True
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception as e:  # noqa: BLE001
        print("AVISO denoiser:", e)
        sc.cycles.use_denoising = False
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.image_settings.color_depth = "8"
    sc.render.resolution_percentage = 100
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 6  # la CPU se comparte con otros especialistas
    try:
        sc.view_settings.view_transform = "AgX"
    except Exception as e:  # noqa: BLE001
        print("AVISO vista:", e)
    os.makedirs(SALIDA, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    return sc


def _malla(nombre, verts, caras):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], caras)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _ovoide(nu=72, nv=36):
    """Cuerpo liso, más estrecho hacia +X."""
    a, b = 0.72, 0.50
    verts, caras = [], []
    for i in range(1, nv):
        phi = math.pi * i / nv
        x = a * math.cos(phi)
        rho = b * math.sin(phi) * (1 - 0.24 * math.cos(phi))
        for j in range(nu):
            psi = 2 * math.pi * j / nu
            verts.append((x, 0.9 * rho * math.cos(psi), rho * math.sin(psi)))
    for i in range(nv - 2):
        for j in range(nu):
            p0 = i * nu + j
            p1 = i * nu + (j + 1) % nu
            caras.append((p0, p0 + nu, p1 + nu, p1))
    n = len(verts)
    verts += [(a, 0, 0), (-a, 0, 0)]
    for j in range(nu):
        caras.append((n, j, (j + 1) % nu))
        k = (nv - 2) * nu
        caras.append((n + 1, k + (j + 1) % nu, k + j))
    ob = _malla("cuerpo", verts, caras)
    ob.location = (0.15, 0.0, 0.08)
    ob.rotation_euler = (0, math.radians(-12), 0)
    return ob


def _lamina(nu=220, nv=22):
    """Lámina curva delgada tipo pluma/ala, con barbas en relieve muy bajo."""
    raiz = Vector((-0.30, 0.10, 0.28))
    punta = Vector((-1.92, 0.32, 0.92))
    eje = punta - raiz
    largo = eje.length
    t = eje.normalized()
    lado = t.cross(Vector((0, -1, 0))).normalized()  # ancho, en el plano de cámara
    nrm = t.cross(lado).normalized()
    verts, caras = [], []
    for i in range(nu + 1):
        u = i / nu
        w = 0.30 * (1 - u ** 2.4) * (0.30 + 0.70 * min(1.0, u * 5)) + 0.004
        arco = 0.22 * math.sin(math.pi * u)  # la lámina se arquea hacia arriba
        giro = math.radians(28) * u
        for j in range(nv + 1):
            v = 2 * j / nv - 1
            comba = -0.10 * v * v * (1 - 0.5 * u)
            barba = 0.0022 * math.sin(2 * math.pi * (16 * u - 1.5 * abs(v)))
            lat = lado * math.cos(giro) + nrm * math.sin(giro)
            n2 = nrm * math.cos(giro) - lado * math.sin(giro)
            p = raiz + t * (u * largo) + lado * arco + lat * (v * w) + n2 * (comba * w / 0.3 + barba)
            verts.append(tuple(p))
    for i in range(nu):
        for j in range(nv):
            p0 = i * (nv + 1) + j
            caras.append((p0, p0 + nv + 1, p0 + nv + 2, p0 + 1))
    ob = _malla("lamina", verts, caras)
    sol = ob.modifiers.new("grosor", "SOLIDIFY")
    sol.thickness = 0.016
    sol.offset = 0.0
    return ob


def _tentaculo(n=120, seg=40):
    """Cilindro curvo que se afina, con ventosas (toros) en relieve."""
    C = Vector((0.02, 0.0, -0.58))

    def centro(s):
        ang = math.radians(62 - 255 * s)
        r = 0.78 * (1 - 0.48 * s)
        return Vector((C.x + r * math.cos(ang), -0.25 * s, C.z + r * math.sin(ang)))

    def radio(s):
        return 0.20 * (1 - 0.82 * s) + 0.022

    verts, caras = [], []
    marcos = []
    for i in range(n + 1):
        s = i / n
        p = centro(s)
        tg = (centro(min(1, s + 1e-3)) - centro(max(0, s - 1e-3))).normalized()
        adentro = (C + Vector((0, p.y, 0)) - p).normalized()
        adentro = (adentro - tg * adentro.dot(tg)).normalized()
        bi = tg.cross(adentro).normalized()
        marcos.append((p, tg, adentro, bi))
        r = radio(s)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            verts.append(tuple(p + (adentro * math.cos(a) + bi * math.sin(a)) * r))
    for i in range(n):
        for j in range(seg):
            p0 = i * seg + j
            p1 = i * seg + (j + 1) % seg
            caras.append((p0, p1, p1 + seg, p0 + seg))
    k = len(verts)
    verts.append(tuple(centro(1.0) + marcos[-1][1] * radio(1.0) * 0.8))
    for j in range(seg):
        caras.append((k, n * seg + j, n * seg + (j + 1) % seg))
    cuerpo = _malla("tentaculo", verts, caras)

    # ventosas: toros apoyados en la cara que mira a cámara y hacia dentro del rizo
    tv, tc = [], []
    nu, nv = 28, 12
    for q in range(11):
        s = 0.16 + 0.074 * q
        p, tg, adentro, bi = marcos[int(round(s * n))]
        haciacam = Vector((0, -1, 0))
        haciacam = (haciacam - tg * haciacam.dot(tg)).normalized()
        eje = (adentro * 0.75 + haciacam * 0.70).normalized()
        r = radio(s)
        c = p + eje * r * 0.94
        e1 = tg
        e2 = eje.cross(e1).normalized()
        R, rr = r * 0.42, r * 0.15
        base = len(tv)
        for i in range(nu):
            a = 2 * math.pi * i / nu
            d = e1 * math.cos(a) + e2 * math.sin(a)
            for j in range(nv):
                b = 2 * math.pi * j / nv
                tv.append(tuple(c + d * (R + rr * math.cos(b)) + eje * (rr * math.sin(b))))
        for i in range(nu):
            for j in range(nv):
                p0 = base + i * nv + j
                p1 = base + i * nv + (j + 1) % nv
                q0 = base + ((i + 1) % nu) * nv + j
                q1 = base + ((i + 1) % nu) * nv + (j + 1) % nv
                tc.append((p0, q0, q1, p1))
    ventosas = _malla("ventosas", tv, tc)
    return cuerpo, ventosas


def sustituto():
    """Devuelve (objetos principales, objetos de acento)."""
    cuerpo = _ovoide()
    lam = _lamina()
    ten, ven = _tentaculo()
    return [cuerpo, lam, ten], [ven]


# ---------------------------------------------------------------- materiales

FAMILIAS = ["iridiscente", "vidrio", "anodizado", "laca", "translucido", "terciopelo"]
ROTULOS = {
    "iridiscente": "Iridiscente · película delgada",
    "vidrio": "Vidrio tintado · transmisión",
    "anodizado": "Metal anodizado cepillado",
    "laca": "Laca · capa transparente",
    "translucido": "Translúcido · subsuperficie",
    "terciopelo": "Mate aterciopelado · sheen",
}


def _pon(p, nombre, valor):
    if nombre not in p.inputs:
        print("FALTA_ENTRADA", nombre)
        return
    p.inputs[nombre].default_value = valor


def parametros(familia, color):
    """Parámetros del Principled que definen cada familia. `color` es RGBA lineal."""
    r, g, b, _ = color
    if familia == "iridiscente":
        return {"Base Color": color, "Metallic": 1.0, "Roughness": 0.22,
                "Thin Film Thickness": 390.0, "Thin Film IOR": 1.45}
    if familia == "vidrio":
        claro = (0.55 + 0.45 * r, 0.55 + 0.45 * g, 0.55 + 0.45 * b, 1.0)
        return {"Base Color": claro, "Roughness": 0.03, "IOR": 1.50, "Transmission Weight": 1.0}
    if familia == "anodizado":
        return {"Base Color": color, "Metallic": 1.0, "Roughness": 0.38,
                "Anisotropic": 0.75, "Anisotropic Rotation": 0.0}
    if familia == "laca":
        return {"Base Color": color, "Roughness": 0.55, "Coat Weight": 1.0,
                "Coat Roughness": 0.03, "Coat IOR": 1.5}
    if familia == "translucido":
        return {"Base Color": color, "Roughness": 0.35, "Subsurface Weight": 1.0,
                "Subsurface Radius": (1.0, 0.6, 0.4), "Subsurface Scale": 0.12,
                "Subsurface Anisotropy": 0.3}
    if familia == "terciopelo":
        return {"Base Color": color, "Roughness": 0.95, "Specular IOR Level": 0.15,
                "Sheen Weight": 1.0, "Sheen Roughness": 0.35,
                "Sheen Tint": (min(1, r * 2 + 0.25), min(1, g * 2 + 0.25), min(1, b * 2 + 0.25), 1.0)}
    raise ValueError(familia)


def material(familia, color, nombre=None, volumen=None):
    """Material Principled puro (exportable). `volumen`: (color, densidad) para absorción."""
    m = bpy.data.materials.new(nombre or familia)
    m.use_nodes = True
    nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    for k, v in parametros(familia, color).items():
        _pon(p, k, v)
    if volumen:
        salida = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        va = nt.nodes.new("ShaderNodeVolumeAbsorption")
        va.inputs["Color"].default_value = volumen[0]
        va.inputs["Density"].default_value = volumen[1]
        nt.links.new(va.outputs[0], salida.inputs["Volume"])
    return m


def paleta(nombre):
    """(color principal, color de acento) en lineal."""
    if nombre == "marca":
        return hex_lin(AZUL_VIVO), hex_lin(LIMA)
    return (0.45, 0.45, 0.45, 1.0), (0.45, 0.45, 0.45, 1.0)


def vestir(principales, acentos, familia, nombre_paleta):
    base, acento = paleta(nombre_paleta)
    vol = None
    if familia == "vidrio" and nombre_paleta == "marca":
        vol = (hex_lin(AZUL_VIVO), 2.2)
    if familia == "laca" and nombre_paleta == "marca":
        base = hex_lin(AZUL_TINTA)
    m1 = material(familia, base, f"{familia}-{nombre_paleta}", vol)
    m2 = material(familia, acento, f"{familia}-{nombre_paleta}-acento",
                  (acento, 2.2) if vol else None)
    for o in principales:
        o.data.materials.clear()
        o.data.materials.append(m1)
    for o in acentos:
        o.data.materials.clear()
        o.data.materials.append(m2)
    return m1, m2


# ---------------------------------------------------------------- luz y cámara

def _apunta(ob, destino):
    d = Vector(destino) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camara(lente=70, pos=(-1.6, -9.0, 0.9), mira=(-0.53, 0.0, -0.10), res=(320, 185)):
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        sc.collection.objects.link(cam)
        sc.camera = cam
    cam.data.lens = lente
    cam.location = pos
    _apunta(cam, mira)
    sc.render.resolution_x, sc.render.resolution_y = res
    return cam


def _area(nombre, pos, potencia, tam, color=(1, 1, 1), mira=(0, 0, 0), spread=None):
    L = bpy.data.lights.new(nombre, "AREA")
    L.energy = potencia
    L.color = color
    if isinstance(tam, tuple):
        L.shape = "RECTANGLE"
        L.size, L.size_y = tam
    else:
        L.size = tam
    if spread is not None:
        L.spread = spread
    ob = bpy.data.objects.new(nombre, L)
    ob.location = pos
    bpy.context.scene.collection.objects.link(ob)
    _apunta(ob, mira)
    return ob


def _mundo_nodos():
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("mundo")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    return w, nt


def mundo_tenue(fuerza=0.05):
    """Degradado azulado muy bajo: solo da algo que reflejar."""
    w, nt = _mundo_nodos()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rampa = nt.nodes.new("ShaderNodeMapRange")
    rampa.inputs["From Min"].default_value = -1.0
    rampa.inputs["From Max"].default_value = 1.0
    mez = nt.nodes.new("ShaderNodeMix")
    mez.data_type = "RGBA"
    mez.inputs["A"].default_value = (0.02, 0.025, 0.04, 1)
    mez.inputs["B"].default_value = (0.55, 0.65, 1.0, 1)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = fuerza
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], rampa.inputs["Value"])
    nt.links.new(rampa.outputs["Result"], mez.inputs["Factor"])
    nt.links.new(mez.outputs["Result"], bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


def mundo_hdri_procedural(fuerza=1.0):
    """Entorno de estudio procedural: degradado + ventanas suaves definidas por dirección."""
    w, nt = _mundo_nodos()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nrm = nt.nodes.new("ShaderNodeVectorMath")
    nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Generated"], nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(nrm.outputs["Vector"], sep.inputs[0])
    rampa = nt.nodes.new("ShaderNodeMapRange")
    rampa.inputs["From Min"].default_value = -1.0
    rampa.inputs["From Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], rampa.inputs["Value"])
    base = nt.nodes.new("ShaderNodeMix")
    base.data_type = "RGBA"
    base.inputs["A"].default_value = (0.004, 0.005, 0.010, 1)
    base.inputs["B"].default_value = (0.03, 0.045, 0.10, 1)
    nt.links.new(rampa.outputs["Result"], base.inputs["Factor"])
    acum = base.outputs["Result"]
    ventanas = [  # dirección, borde interior/exterior (coseno), color·intensidad
        ((-0.75, -0.45, 0.50), 0.80, 0.93, (9.0, 9.5, 10.5)),   # principal amplia, lateral
        ((0.70, 0.60, 0.40), 0.93, 0.985, (16.0, 20.0, 30.0)),  # contra fría, pequeña
        ((0.20, -0.30, -0.93), 0.90, 0.97, (0.9, 1.6, 0.5)),    # rebote bajo, lima muy leve
    ]
    for d, c0, c1, col in ventanas:
        dv = Vector(d).normalized()
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = dv
        nt.links.new(nrm.outputs["Vector"], dot.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = c0
        mr.inputs["From Max"].default_value = c1
        nt.links.new(dot.outputs["Value"], mr.inputs["Value"])
        esc = nt.nodes.new("ShaderNodeVectorMath")
        esc.operation = "SCALE"
        esc.inputs[0].default_value = col
        nt.links.new(mr.outputs["Result"], esc.inputs["Scale"])
        suma = nt.nodes.new("ShaderNodeVectorMath")
        suma.operation = "ADD"
        nt.links.new(acum, suma.inputs[0])
        nt.links.new(esc.outputs["Vector"], suma.inputs[1])
        acum = suma.outputs["Vector"]
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = fuerza
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(acum, bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs["Surface"])
    return w


ESQUEMAS = ["estudio", "contraluz", "lateral", "cenital", "entorno"]
ROTULOS_LUZ = {
    "estudio": "Estudio neutro (comparación)",
    "contraluz": "A · Contraluz de borde",
    "lateral": "B · Principal lateral suave, relleno mínimo",
    "cenital": "C · Cenital dramática",
    "entorno": "D · Entorno procedural (sin archivos)",
}


def iluminar(esquema, centro=(-0.45, 0.0, 0.05)):
    for o in [o for o in bpy.context.scene.objects if o.type == "LIGHT"]:
        bpy.data.objects.remove(o, do_unlink=True)
    c = Vector(centro)
    if esquema == "estudio":
        mundo_tenue(0.22)
        _area("principal", c + Vector((-4.0, -3.6, 3.4)), 850, 4.5, mira=c)
        _area("borde", c + Vector((3.4, 3.6, 2.2)), 2200, (0.9, 4.0), (0.85, 0.92, 1.0), mira=c)
        _area("franja", c + Vector((0.5, -2.5, -3.2)), 160, (4.0, 0.6), mira=c)
    elif esquema == "contraluz":
        mundo_tenue(0.004)
        # paneles grandes detrás: el borde nace del reflejo rasante, no de la difusa
        _area("borde-izq", c + Vector((-4.2, 3.6, 1.2)), 2600, (3.0, 5.0), (0.80, 0.90, 1.0), mira=c)
        _area("borde-der", c + Vector((3.8, 3.8, 2.4)), 2000, (3.0, 5.0), (0.80, 0.90, 1.0), mira=c)
        _area("borde-alto", c + Vector((0.0, 3.0, 4.5)), 1200, (5.0, 2.0), (0.80, 0.90, 1.0), mira=c)
    elif esquema == "borde-y-clave":
        # propuesta: el contraluz dibuja el contorno y una principal baja enseña el material
        iluminar("contraluz", centro)
        _area("principal", c + Vector((-5.0, -1.6, 1.8)), 320, 3.6, mira=c)
    elif esquema == "entorno-y-borde":
        # propuesta: el entorno enseña el material y los paneles traseros cierran el contorno
        iluminar("contraluz", centro)
        mundo_hdri_procedural(0.8)
    elif esquema == "lateral":
        mundo_tenue(0.004)
        _area("principal", c + Vector((-5.0, -1.6, 1.8)), 1100, 3.6, mira=c)
        _area("relleno", c + Vector((4.0, -4.0, -0.5)), 35, 4.0, (0.7, 0.8, 1.0), mira=c)
    elif esquema == "cenital":
        mundo_tenue(0.002)
        _area("cenital", c + Vector((0.3, 0.6, 4.6)), 1500, 1.4, mira=c, spread=math.radians(50))
    elif esquema == "entorno":
        mundo_hdri_procedural(1.0)
    else:
        raise ValueError(esquema)


# ---------------------------------------------------------------- render e imagen

def render(ruta, muestras=32):
    sc = bpy.context.scene
    sc.cycles.samples = muestras
    sc.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    return ruta


def leer(ruta):
    """PNG -> array (alto, ancho, 4) en valores de pantalla 0..1, fila 0 arriba."""
    img = bpy.data.images.load(ruta, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(h, w, 4)[::-1].copy()


def guardar(arr, ruta):
    """array (alto, ancho, 3|4) en valores de pantalla -> PNG RGB de 8 bits."""
    h, w = arr.shape[:2]
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(arr[..., :3], 0, 1)
    img = bpy.data.images.new("salida", w, h, alpha=False)
    img.colorspace_settings.name = "sRGB"
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.filepath_raw = ruta
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    print("ESCRITO", ruta, os.path.getsize(ruta), "bytes")


def sobre_fondo(rgba, fondo=PIZARRA_HUNDIDA):
    f = np.array(hex_srgb(fondo), dtype=np.float32)
    a = rgba[..., 3:4]
    return rgba[..., :3] * a + f * (1 - a)


_etq = {}


def etiqueta(texto, ancho, alto=20, color=TIZA_APAGADA, fondo=PIZARRA_HUNDIDA):
    """Rótulo renderizado con la fuente integrada de Blender (escena aparte)."""
    clave = (texto, ancho, alto, color)
    if clave in _etq:
        return _etq[clave]
    sc = bpy.data.scenes.new("etq")
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.render.film_transparent = True
    # sobremuestreo ×2 solo si el render no pasa de 640 px (límite del contrato); si no, ×1
    sobre = 2 if max(ancho, alto) * 2 <= 640 else 1
    assert max(ancho, alto) * sobre <= 640, (ancho, alto)
    sc.render.resolution_x, sc.render.resolution_y = ancho * sobre, alto * sobre
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = texto
    cu.size = 1.0
    cu.align_x = "LEFT"
    cu.align_y = "CENTER"
    m = bpy.data.materials.new("t")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    em = m.node_tree.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (1, 1, 1, 1)
    so = m.node_tree.nodes.new("ShaderNodeOutputMaterial")
    m.node_tree.links.new(em.outputs[0], so.inputs["Surface"])
    cu.materials.append(m)
    ob = bpy.data.objects.new("t", cu)
    sc.collection.objects.link(ob)
    cd = bpy.data.cameras.new("c")
    cd.type = "ORTHO"
    alto_u = 1.75
    cd.ortho_scale = alto_u * ancho / alto
    cam = bpy.data.objects.new("c", cd)
    cam.location = (0, 0, 5)
    sc.collection.objects.link(cam)
    sc.camera = cam
    ob.location = (-cd.ortho_scale / 2 + 0.45, 0.02, 0)
    ruta = os.path.join(TMP, f"etq-{len(_etq):03d}.png")
    sc.render.filepath = ruta
    bpy.ops.render.render(write_still=True, scene=sc.name)
    a = leer(ruta)[..., 3]
    a = a.reshape(alto, sobre, ancho, sobre).mean(axis=(1, 3))[..., None]
    c = np.array(hex_srgb(color), dtype=np.float32)
    f = np.array(hex_srgb(fondo), dtype=np.float32)
    out = c * a + f * (1 - a)
    bpy.data.objects.remove(ob)
    bpy.data.objects.remove(cam)
    bpy.data.scenes.remove(sc)
    _etq[clave] = out
    return out


def hoja(teselas, columnas, ruta, titulo=None, sep=0):
    """teselas: lista de (imagen RGB, rótulo). Compone y guarda la hoja de contacto."""
    piezas = []
    for img, rot in teselas:
        h, w = img.shape[:2]
        piezas.append(np.vstack([img[..., :3], etiqueta(rot, w)]) if rot else img[..., :3])
    filas = []
    for i in range(0, len(piezas), columnas):
        fila = piezas[i:i + columnas]
        while len(fila) < columnas:
            fila.append(np.zeros_like(piezas[0]) + np.array(hex_srgb(PIZARRA_HUNDIDA), dtype=np.float32))
        filas.append(np.hstack(fila))
    lienzo = np.vstack(filas)
    if titulo:
        lienzo = np.vstack([etiqueta(titulo, lienzo.shape[1], 24, TIZA), lienzo])
    guardar(lienzo, ruta)
    return lienzo


def gris(rgb):
    L = luma(rgb)
    return np.stack([L, L, L], axis=-1)


def porcentaje_lima(rgb):
    """% del encuadre con píxeles lima (verde-amarillo saturado). Regla de marca: < 3 %."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    m = (g > 0.35) & (g >= r) & (r > b + 0.10) & (g - b > 0.22)
    return float(m.mean() * 100)


def luma(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def _erosion(m, pasos):
    for _ in range(pasos):
        n = m.copy()
        n[1:, :] &= m[:-1, :]
        n[:-1, :] &= m[1:, :]
        n[:, 1:] &= m[:, :-1]
        n[:, :-1] &= m[:, 1:]
        m = n
    return m


def diferencia(rgba_a, rgba_b, fondo=PIZARRA_HUNDIDA):
    """Diferencia entre dos renders de la misma vista, sobre los píxeles que ocupa el objeto en alguno.

    Devuelve (|ΔL| medio, L media de a, L media de b). L es luma Rec.709 en valores de pantalla.
    """
    mask = (rgba_a[..., 3] > 0.5) | (rgba_b[..., 3] > 0.5)
    La = luma(sobre_fondo(rgba_a, fondo))[mask]
    Lb = luma(sobre_fondo(rgba_b, fondo))[mask]
    return float(np.abs(La - Lb).mean()), float(La.mean()), float(Lb.mean())


def contraste_de_borde(rgba, fondo=PIZARRA_HUNDIDA, banda=3, umbral=0.06):
    """Indicador de contraste, NO de legibilidad de silueta.

    Sobre una banda interior de `banda` píxeles junto al borde del objeto, compara la luma con la
    del fondo plano. Cuenta igual un borde más claro que uno más oscuro que el fondo, y no mide
    continuidad ni si se reconoce la forma: un esquema puede puntuar alto con una parte perdida.

    Devuelve (% de la banda con |ΔL| > umbral, |ΔL| medio de la banda, desviación de L dentro del
    objeto). L es luma Rec.709 sobre valores de pantalla 0..1.
    """
    mask = rgba[..., 3] > 0.5
    borde = mask & ~_erosion(mask, banda)
    comp = sobre_fondo(rgba, fondo)
    L = luma(comp)
    Lf = luma(np.array(hex_srgb(fondo), dtype=np.float32))
    d = np.abs(L[borde] - Lf)
    return float((d > umbral).mean() * 100), float(d.mean()), float(L[mask].std())
