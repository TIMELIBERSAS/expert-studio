# ES-0019 · Láminas de evidencia del colibrí V2 (y la V1 al lado donde se compara).
# Uso: blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_render.py -- [nombres...]
# Lee /work/v2/out/colibri_v2.blend (v2_construir.py) y /work/out/colibri_l1.blend (V1). Escribe en /work/v2/out/renders/.
import json
import math
import os
import sys

sys.path.insert(0, "/work")
import numpy as np
import bpy
from mathutils import Vector
import colibri_geo as G

OUT = "/work/v2/out/renders"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/work/v2/out/colibri_v2.blend")
esc = bpy.context.scene
with bpy.data.libraries.load("/work/out/colibri_l1.blend") as (de, a):
    a.collections = [c for c in de.collections if c == "B_heroe"]
for c in a.collections:
    c.name = "V1"
    esc.collection.children.link(c)
# la V2 de la ronda 1 (antes de rehacer la raíz del ala), para las láminas de antes/después
with bpy.data.libraries.load("/work/v2/out/colibri_v2-r1.blend") as (de, a):
    a.collections = [c for c in de.collections if c == "V2_heroe"]
for c in a.collections:
    c.name = "R1"
    esc.collection.children.link(c)
pedir = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FONDO = np.array([0.93, 0.93, 0.94])
OSCURO = np.array([0.02, 0.022, 0.03])
GRIS, TINTA = (0.62, 0.62, 0.64, 1), (0.03, 0.03, 0.04, 1)

cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
esc.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.clip_start, cam.data.clip_end = 0.01, 50
esc.camera = cam
sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
esc.collection.objects.link(sol)
sol.data.angle = math.radians(6)
esc.view_settings.view_transform = "Standard"
esc.render.film_transparent = True
esc.render.image_settings.file_format = "PNG"
esc.render.image_settings.color_mode = "RGBA"
esc.render.threads_mode = "FIXED"
esc.render.threads = 4
if esc.world is None:
    esc.world = bpy.data.worlds.new("mundo")
MALLAS = [o for o in bpy.data.objects if o.type == "MESH"]
ORIG = {o.name: list(o.data.materials) for o in MALLAS}


def material(nombre, base, rugosidad, metal=0.0, damero=False):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rugosidad
    b.inputs["Metallic"].default_value = metal
    if damero:
        t = m.node_tree.nodes.new("ShaderNodeTexChecker")
        t.inputs["Scale"].default_value = 48
        t.inputs["Color1"].default_value = (0.85, 0.85, 0.85, 1)
        t.inputs["Color2"].default_value = (0.12, 0.2, 0.5, 1)
        uv = m.node_tree.nodes.new("ShaderNodeTexCoord")
        m.node_tree.links.new(uv.outputs["UV"], t.inputs["Vector"])
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    return m


MATS = dict(laca=material("r_laca", (0.55, 0.55, 0.57, 1), 0.14), espejo=material("r_espejo", (0.9, 0.9, 0.9, 1), 0.03, 1.0),
            tinta=material("r_tinta", (0.02, 0.07, 0.3, 1), 0.12), damero=material("r_damero", (1, 1, 1, 1), 0.5, 0.0, True))


def mundo(modo):
    w = esc.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    sal = nt.nodes.new("ShaderNodeOutputWorld")
    em = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(em.outputs[0], sal.inputs[0])
    if modo == "cebra":      # franjas horizontales en el entorno: los reflejos delatan cualquier quiebro
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        s = nt.nodes.new("ShaderNodeMath")
        s.operation = "SINE"
        k = nt.nodes.new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        k.inputs[1].default_value = 14.0
        g = nt.nodes.new("ShaderNodeMath")
        g.operation = "GREATER_THAN"
        g.inputs[1].default_value = 0.0
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        nt.links.new(sep.outputs[2], k.inputs[0])
        nt.links.new(k.outputs[0], s.inputs[0])
        nt.links.new(s.outputs[0], g.inputs[0])
        nt.links.new(g.outputs[0], em.inputs["Strength"])
        em.inputs["Color"].default_value = (1, 1, 1, 1)
    else:
        em.inputs["Color"].default_value = (1, 1, 1, 1)
        em.inputs["Strength"].default_value = dict(rasante=0.05, estudio=0.35, heroe=0.3)[modo]


ALAMBRES = {}


def alambre(nombre, grosor):
    clave = (nombre, grosor)
    if clave not in ALAMBRES:
        col = bpy.data.collections.new("alambre_%s_%d" % (nombre, grosor * 1e5))
        esc.collection.children.link(col)
        for ob in bpy.data.collections[nombre].objects:
            if ob.type != "MESH":
                continue
            c = ob.copy()
            c.data = ob.data.copy()
            m = c.modifiers.new("alambre", "WIREFRAME")
            m.thickness = grosor
            m.use_even_offset = False
            c.color = TINTA
            c["es_alambre"] = 1
            col.objects.link(c)
        ALAMBRES[clave] = col
    return ALAMBRES[clave]


def toma(cols, az, el, w, h, escala=1.08, centro=(0, 0, 0), modo="arcilla", fondo=FONDO, mat="laca", luz=(55, -35, 3.0),
         amb="estudio", grosor=0.0016, muestras=24):
    """Render ortográfico. az=0: perfil del isotipo (pico a la derecha); az=90: de frente (el pico apunta a la
    cámara); az=270: de espaldas. luz=(inclinación desde el cenit, acimut, energía) del sol."""
    cols = [cols] if isinstance(cols, str) else list(cols)
    visibles = [bpy.data.collections[c] for c in cols]
    if modo == "alambre":
        visibles += [alambre(c, grosor) for c in cols]
    vis = {o.name for c in visibles for o in c.objects}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        o.hide_render = o.name not in vis
        if o.get("es_alambre"):
            continue
        o.color = GRIS
        if modo == "cycles" and not o.hide_render:
            o.data.materials.clear()
            o.data.materials.append(MATS[mat])
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(centro) + d * 8
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = escala * max(1.0, w / h)
    esc.render.resolution_x, esc.render.resolution_y, esc.render.resolution_percentage = w, h, 100
    if modo == "cycles":
        esc.render.engine = "CYCLES"
        esc.cycles.device = "CPU"
        esc.cycles.samples = muestras
        esc.cycles.use_denoising = False
        mundo(amb)
        sol.hide_render = luz is None
        if luz:
            sol.rotation_euler = (math.radians(luz[0]), 0, math.radians(luz[1]))
            sol.data.energy = luz[2]
    else:
        esc.render.engine = "BLENDER_WORKBENCH"
        sh = esc.display.shading
        sh.light = "FLAT" if modo == "negro" else "STUDIO"
        sh.color_type = "SINGLE" if modo == "negro" else "OBJECT"
        sh.single_color = (0, 0, 0)
        sh.show_cavity = modo != "negro"
        sh.show_shadows = False
        sh.show_object_outline = False
        esc.display.render_aa = "8"
    esc.render.filepath = OUT + "/_tmp.png"
    bpy.ops.render.render(write_still=True)
    px = leer(OUT + "/_tmp.png")
    if modo == "cycles":
        for o in MALLAS:
            if o.name in ORIG and o.name in vis:
                o.data.materials.clear()
                for m in ORIG[o.name]:
                    o.data.materials.append(m)
    if fondo is None:
        return px
    return px[..., :3] * px[..., 3:] + np.asarray(fondo) * (1 - px[..., 3:])


def leer(ruta, w=None, h=None):
    img = bpy.data.images.load(ruta, check_existing=False)
    if w:
        img.scale(w, h)
    a = np.array(img.pixels[:], dtype=np.float32).reshape(img.size[1], img.size[0], 4)[::-1]
    bpy.data.images.remove(img)
    return a


def guardar(nombre, lienzo):
    h, w = lienzo.shape[:2]
    img = bpy.data.images.new(nombre, w, h, alpha=False)
    rgba = np.dstack([np.clip(lienzo, 0, 1), np.ones((h, w))]).astype(np.float32)[::-1]
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = "%s/%s.png" % (OUT, nombre)
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    print("LAMINA %s.png %dx%d %d bytes" % (nombre, w, h, os.path.getsize("%s/%s.png" % (OUT, nombre))))


def mosaico(filas, sep=2, color=1.0):
    filas = [np.hstack([np.pad(t, ((0, 0), (0, sep), (0, 0)), constant_values=color) for t in f])[:, :-sep] for f in filas]
    return np.vstack([np.pad(f, ((0, sep), (0, 0), (0, 0)), constant_values=color) for f in filas])[:-sep]


def reducir(a, k):
    h, w = a.shape[0] // k, a.shape[1] // k
    return a[:h * k, :w * k].reshape(h, k, w, k, -1).mean((1, 3))


H = "V2_heroe"


def L_silueta():
    """NO se versiona (lleva el isotipo): perfil en negro junto al isotipo y medida de coincidencia."""
    n = 320
    c, f = np.meshgrid(50 + (np.arange(n) + .5) * 400 / n, 30 + (np.arange(n) + .5) * 400 / n)
    Q = np.c_[c.ravel(), f.ravel()]
    tz = G.trazados("/work/ref/logoisotipo.svg")
    ref = (G.dentro(Q, G.aplanar(tz[0])[0]) | G.dentro(Q, G.aplanar(tz[1])[0])).reshape(n, n)
    comp = np.zeros(n * n, bool)
    for color, ds in G.capas("/work/ref/logoisotipo.svg"):
        for d_ in ds:
            m = np.zeros(n * n, bool)
            for s in G.aplanar(d_):
                if len(s) >= 3:
                    m ^= G.dentro(Q, s)
            comp = (comp | m) if color == "#fff" else (comp & ~m)
    comp = comp.reshape(n, n)
    med = dict(pixeles=n, vista="perfil ortográfico, pose de reposo")
    mascaras = {}
    for nom, col in (("V1_B_heroe", "V1"), ("V2_heroe", H)):
        r = toma(col, 0, 0, n, n, escala=1.0, modo="negro", fondo=None)
        masc = r[..., 3] > 0.5
        mascaras[nom] = masc
        med[nom] = {k: dict(iou=round(float((masc & rf).sum() / (masc | rf).sum()), 4),
                            falta=round(float((rf & ~masc).sum() / rf.sum()), 4),
                            sobra=round(float((masc & ~rf).sum() / rf.sum()), 4))
                    for k, rf in (("contorno_exterior", ref), ("isotipo_completo", comp))}
    for px in (64,):
        k = n // px
        chico = lambda m: reducir(m[..., None].astype(float), k)[..., 0] > 0.5
        a, b = chico(mascaras["V2_heroe"]), chico(ref)
        med["V2_heroe"]["contorno_exterior_64px"] = dict(iou=round(float((a & b).sum() / (a | b).sum()), 4))
    with open("/work/v2/out/medidas_silueta.json", "w", encoding="utf-8") as fh:
        json.dump(med, fh, indent=1)
    print("MEDIDA silueta", json.dumps(med))
    masc = mascaras["V2_heroe"]
    plano = lambda x: x[..., :3] * x[..., 3:] + (1 - x[..., 3:])
    iso = plano(leer("/work/ref/colibri-negro.png", n, n))
    negro = np.repeat((~masc)[..., None].astype(float), 3, 2)
    dif = np.ones((n, n, 3))
    dif[masc & ref] = (0.75, 0.75, 0.75)
    dif[ref & ~masc] = (0.9, 0.15, 0.1)
    dif[masc & ~ref] = (0.1, 0.3, 0.9)
    abajo = np.ones((160, 640, 3))
    abajo[48:112, 150:214] = reducir(negro, 5)
    abajo[:, 480:640] = reducir(dif, 2)
    guardar("00-silueta-perfil-NO-VERSIONAR", np.vstack([np.hstack([iso, negro]), abajo]))


def L_giro():
    f = lambda c, az: toma(c, az, 8, 158, 158)
    v1 = [f("V1", az) for az in range(0, 360, 45)]
    v2 = [f(H, az) for az in range(0, 360, 45)]
    guardar("01-giro-v1-v2", mosaico([v1[:4], v1[4:], v2[:4], v2[4:]]))


def L_frente():
    f = lambda az, el: toma(H, az, el, 319, 319, escala=1.12)
    guardar("02-frente-espalda", mosaico([[f(90, 4), f(270, 4)], [f(90, 35), f(270, 35)]]))


def L_union():
    kw = dict(modo="cycles", fondo=OSCURO, mat="laca", amb="rasante", escala=0.42, centro=(0.02, 0, 0.0))
    f = lambda c, az, el, luz: toma(c, az, el, 212, 212, luz=luz, **kw)
    guardar("03-union-ala-rasante-v1-r1-r2",
            mosaico([[f(c, 20, 25, (82, -60, 2.2)) for c in ("V1", "R1", H)],
                     [f(c, 150, 30, (80, 160, 2.2)) for c in ("V1", "R1", H)]], color=0.3))


def L_cebra():
    kw = dict(modo="cycles", fondo=OSCURO, mat="espejo", amb="cebra", luz=None, muestras=32)
    arriba = [toma(c, 20, 15, 212, 212, escala=1.05, **kw) for c in ("V1", "R1", H)]
    abajo = [toma(c, 200, 20, 319, 319, escala=0.6, centro=(0.02, 0, -0.08), **kw) for c in ("R1", H)]
    guardar("04-cebra-espejo", mosaico([arriba, abajo], color=0.3))


def L_alambre():
    a = toma("V2_jaula", 25, 12, 319, 319, modo="alambre", grosor=0.0022)
    b = toma("V2_movil", 25, 12, 319, 319, modo="alambre", grosor=0.0012)
    c = toma(H, 25, 12, 640, 640, escala=0.5, centro=(0.03, 0, -0.08), modo="alambre", grosor=0.0005)
    guardar("05-alambre", np.vstack([mosaico([[a, b]]), np.ones((2, 640, 3)), c[161:480]]))


def L_ventosas():
    kw = dict(modo="cycles", fondo=OSCURO, mat="laca", amb="rasante")
    a = toma(H, 55, -15, 319, 319, escala=0.36, centro=(-0.04, 0.04, -0.3), luz=(72, 100, 2.4), **kw)
    b = toma(H, 75, -30, 319, 319, escala=0.2, centro=(-0.05, 0.04, -0.3), luz=(76, 140, 2.4), **kw)
    guardar("06-ventosas-de-cerca", mosaico([[a, b]], color=0.3))


def L_heroe():
    # el colibrí ocupa ≈ 10 % del cuadro (caja de su silueta); se anota la cobertura real de píxeles
    med = {}
    for nom, w, h, esc_ in (("07-heroe-16x9", 640, 360, 2.3), ("08-heroe-9x16", 360, 640, 4.2)):
        px = toma(H, 25, 6, w, h, escala=esc_, centro=(0.0, 0, 0.0), modo="cycles", fondo=None,
                  mat="tinta", amb="heroe", luz=(62, 150, 6.0), muestras=32)
        al = px[..., 3]
        ys, xs = np.where(al > 0.5)
        med[nom] = dict(ancho=w, alto=h, cobertura_pixeles=round(float((al > 0.5).mean()), 4),
                        caja_silueta=round(float((xs.max() - xs.min()) * (ys.max() - ys.min()) / (w * h)), 4))
        guardar(nom, px[..., :3] * px[..., 3:] + OSCURO * (1 - px[..., 3:]))
    with open("/work/v2/out/medidas_heroe.json", "w", encoding="utf-8") as fh:
        json.dump(med, fh, indent=1)
    print("MEDIDA heroe", json.dumps(med))


def L_aleteo():
    cols = ("V2_pose_aleteo_arriba", H, "V2_pose_aleteo_medio", "V2_pose_aleteo_abajo")
    guardar("09-aleteo", mosaico([[toma(c, 90, 6, 158, 212, escala=1.25) for c in cols],
                                  [toma(c, 35, 14, 158, 212, escala=1.25) for c in cols]]))


def L_flexion():
    cols = ("V2_pose_flex_enrosca", H, "V2_pose_flex_abre", "V2_pose_flex_cuello")
    guardar("10-flexion", mosaico([[toma(c, 0, 0, 158, 212, escala=1.25) for c in cols],
                                   [toma(c, 60, 5, 158, 212, escala=1.25) for c in cols]]))


def L_uv():
    n = 319
    lien = np.ones((n, n, 3))
    tono = dict(cuerpo=(0.1, 0.2, 0.55), ala_izq=(0.1, 0.45, 0.3), ala_der=(0.55, 0.3, 0.1), ventosas=(0.5, 0.1, 0.4))
    for ob in bpy.data.collections["V2_movil"].objects:
        if ob.type != "MESH":
            continue
        uv = ob.data.uv_layers.active.data
        col = tono.get(ob.name.split("_V2")[0], (0, 0, 0))
        for p in ob.data.polygons:
            li = list(p.loop_indices)
            for a, b in zip(li, li[1:] + li[:1]):
                pa, pb = np.array(uv[a].uv), np.array(uv[b].uv)
                k = int(max(2, np.abs(pb - pa).max() * n * 1.5))
                t = np.linspace(0, 1, k)[:, None]
                q = pa + (pb - pa) * t
                x = np.clip((q[:, 0] * (n - 1)).astype(int), 0, n - 1)
                y = np.clip(((1 - q[:, 1]) * (n - 1)).astype(int), 0, n - 1)
                lien[y, x] = col
    d = toma(H, 25, 10, 319, 319, modo="cycles", mat="damero", amb="estudio", luz=(55, -35, 2.0))
    guardar("11-uv", mosaico([[lien, d]]))


def L_muescas():
    """Las muescas entre plumas, de cerca y con luz rasante: V1 a la izquierda, V2 a la derecha.
    Arriba, la cara exterior del ala derecha; abajo, el fondo de las muescas más cerca y con la luz desde atrás."""
    kw = dict(modo="cycles", fondo=OSCURO, mat="laca", amb="rasante")
    a = [toma(c, 0, -8, 319, 319, escala=0.36, centro=(-0.11, -0.12, 0.06), luz=(76, 65, 2.6), **kw) for c in ("V1", H)]
    b = [toma(c, 345, 5, 319, 319, escala=0.2, centro=(-0.075, -0.12, 0.01), luz=(80, -70, 2.6), **kw) for c in ("V1", H)]
    guardar("12-muescas-v1-v2", mosaico([a, b], color=0.3))


LAMINAS = dict(silueta=L_silueta, giro=L_giro, frente=L_frente, union=L_union, cebra=L_cebra, alambre=L_alambre,
               ventosas=L_ventosas, heroe=L_heroe, aleteo=L_aleteo, flexion=L_flexion, uv=L_uv, muescas=L_muescas)
for k in (pedir or LAMINAS):
    LAMINAS[k]()
if os.path.exists(OUT + "/_tmp.png"):
    os.remove(OUT + "/_tmp.png")
print("LISTO render V2")
