# Renders de evidencia desde /work/out/colibri_l1.blend (lo escribe 01_construir.py).
# Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -P /work/02_render.py -- [nombres...]
# Sin nombres genera todas las láminas en /work/out/renders/.
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector
import colibri_geo as G

OUT = "/work/out/renders"
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath="/work/out/colibri_l1.blend")
esc = bpy.context.scene
pedir = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FONDO = np.array([0.93, 0.93, 0.94])
GRIS, TINTA = (0.62, 0.62, 0.64, 1), (0.03, 0.03, 0.04, 1)

cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
esc.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.clip_start, cam.data.clip_end = 0.01, 50
esc.camera = cam
sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
esc.collection.objects.link(sol)
sol.data.energy = 3.0
sol.rotation_euler = (math.radians(55), 0, math.radians(-35))
esc.view_settings.view_transform = "Standard"
esc.render.film_transparent = True
esc.render.image_settings.file_format = "PNG"
esc.render.image_settings.color_mode = "RGBA"
ALAMBRES = {}


GROSOR = [0.0016]


def alambre(nombre):
    """Copia de la colección con el modificador Wireframe: dibuja las aristas reales (los cuads siguen cuads)."""
    clave = (nombre, GROSOR[0])
    if clave not in ALAMBRES:
        col = bpy.data.collections.new("alambre_%s_%d" % (nombre, GROSOR[0] * 1e5))
        esc.collection.children.link(col)
        for ob in bpy.data.collections[nombre].objects:
            c = ob.copy()
            c.data = ob.data.copy()
            m = c.modifiers.new("alambre", "WIREFRAME")
            m.thickness = GROSOR[0]
            m.use_even_offset = False
            c.color = TINTA
            col.objects.link(c)
        ALAMBRES[clave] = col
    return ALAMBRES[clave]


def toma(cols, az, el, w, h, escala=1.08, centro=(0, 0, 0), modo="arcilla", fondo=FONDO):
    """Render ortográfico. az=0 es el perfil del isotipo (pico a la derecha); az=90 mira al pico de frente."""
    cols = [cols] if isinstance(cols, str) else list(cols)
    visibles = [bpy.data.collections[c] for c in cols]
    if modo == "alambre":
        visibles += [alambre(c) for c in cols]
    vis = {o.name for c in visibles for o in c.objects}
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o.name not in vis
            if not o.name.startswith("colibri") or "alambre_" in o.users_collection[0].name:
                continue
            o.color = GRIS
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(centro) + d * 8
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = escala * max(1.0, w / h)
    esc.render.resolution_x, esc.render.resolution_y, esc.render.resolution_percentage = w, h, 100
    if modo == "cycles":
        esc.render.engine = "CYCLES"
        esc.cycles.device = "CPU"
        esc.cycles.samples = 24
        if esc.world is None:
            esc.world = bpy.data.worlds.new("mundo")
        esc.world.color = (0.35, 0.35, 0.37)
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
    if fondo is None:
        return px
    return px[..., :3] * px[..., 3:] + np.asarray(fondo) * (1 - px[..., 3:])


def leer(ruta, w=None, h=None):
    """PNG -> matriz (alto, ancho, 4) con la fila 0 arriba."""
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


def mosaico(filas, sep=2):
    filas = [np.hstack([np.pad(t, ((0, 0), (0, sep), (0, 0)), constant_values=1) for t in f])[:, :-sep] for f in filas]
    return np.vstack([np.pad(f, ((0, sep), (0, 0), (0, 0)), constant_values=1) for f in filas])[:-sep]


def reducir(a, k):
    h, w = a.shape[0] // k, a.shape[1] // k
    return a[:h * k, :w * k].reshape(h, k, w, k, -1).mean((1, 3))


def L_silueta():
    """Perfil en negro plano junto al isotipo oficial, a 320 y a 64 px, y diferencia contra el contorno del SVG."""
    n = 320
    r = toma("B_heroe", 0, 0, n, n, escala=1.0, modo="negro", fondo=None)
    masc = r[..., 3] > 0.5
    tz = G.trazados("/work/ref/logoisotipo.svg")
    P1, P2 = G.aplanar(tz[0])[0], G.aplanar(tz[1])[0]
    c, f = np.meshgrid(50 + (np.arange(n) + .5) * 400 / n, 30 + (np.arange(n) + .5) * 400 / n)
    Q = np.c_[c.ravel(), f.ravel()]
    ref = (G.dentro(Q, P1) | G.dentro(Q, P2)).reshape(n, n)
    # Isotipo completo: las capas de la máscara en su orden (blanco suma, negro resta), cada trazado por
    # regla par-impar. Incluye los anillos de las ventosas y el surco, que la malla de perfil no perfora.
    comp = np.zeros(n * n, bool)
    for color, ds in G.capas("/work/ref/logoisotipo.svg"):
        for d_ in ds:
            m = np.zeros(n * n, bool)
            for s in G.aplanar(d_):
                if len(s) >= 3:
                    m ^= G.dentro(Q, s)
            comp = (comp | m) if color == "#fff" else (comp & ~m)
    comp = comp.reshape(n, n)
    med = dict(pixeles=n, malla="B_heroe", vista="perfil ortográfico, pose neutra")
    for nom, rf in (("contorno_exterior", ref), ("isotipo_completo", comp)):
        med[nom] = dict(iou=round(float((masc & rf).sum() / (masc | rf).sum()), 4),
                        falta=round(float((rf & ~masc).sum() / rf.sum()), 4),
                        sobra=round(float((masc & ~rf).sum() / rf.sum()), 4))
    with open("/work/out/medidas_silueta.json", "w", encoding="utf-8") as fh:
        json.dump(med, fh, indent=1)
    print("MEDIDA silueta", json.dumps(med))
    plano = lambda x: x[..., :3] * x[..., 3:] + (1 - x[..., 3:])
    iso, iso_g = plano(leer("/work/ref/colibri-negro.png")), plano(leer("/work/ref/colibri-negro.png", n, n))
    negro = np.repeat((1 - r[..., 3:]), 3, 2)
    dif = np.ones((n, n, 3))
    dif[masc & ref] = (0.75, 0.75, 0.75)
    dif[ref & ~masc] = (0.9, 0.15, 0.1)     # rojo: el isotipo tiene, la malla no
    dif[masc & ~ref] = (0.1, 0.3, 0.9)      # azul: la malla añade
    abajo = np.ones((160, 640, 3))
    abajo[48:112, 40:104] = reducir(iso[:1024, :1024], 16)
    abajo[48:112, 150:214] = reducir(negro, 5)
    abajo[:, 480:640] = reducir(dif, 2)
    guardar("01-silueta-perfil", np.vstack([np.hstack([iso_g, negro]), abajo]))


def L_variantes():
    f = lambda c, az, el: toma(c, az, el, 319, 319)
    guardar("02-variantes-A-B", mosaico([[f("A_heroe", 40, 15), f("B_heroe", 40, 15)],
                                         [f("A_heroe", 90, 0), f("B_heroe", 90, 0)]]))


def L_alambres():
    GROSOR[0] = 0.0009   # acercamiento a hombro, pecho y tentáculo: ahí se deforma
    for v in "AB":
        guardar("0%d-alambre-%s" % (3 + (v == "B"), v),
                toma(v + "_heroe", 25, 12, 640, 640, escala=0.62, centro=(0.03, 0, -0.13), modo="alambre"))
    GROSOR[0] = 0.0016


def L_giro():
    t = [toma("B_heroe", az, 8, 212, 212) for az in range(0, 360, 45)]
    cen = toma("B_heroe", 0, 89, 212, 212)
    guardar("05-giro-8-vistas", mosaico([[t[0], t[1], t[2]], [t[7], cen, t[3]], [t[6], t[5], t[4]]]))


def L_union():
    guardar("06-union-tentaculo", mosaico([[toma("B_heroe", 215, -25, 319, 319, escala=0.8, centro=(0, 0, -0.12)),
                                            toma("B_heroe", 140, -35, 319, 319, escala=0.8, centro=(0, 0, -0.12))]]))


def L_ventosas():
    cen = (-0.02, 0, -0.3)
    f = lambda c: toma(c, 18, -4, 212, 280, escala=0.36, centro=cen, modo="cycles")
    guardar("07-ventosas", mosaico([[f("B_heroe_sin_ventosas"), f("B_heroe"), f("B_heroe_normal")]]))


def L_niveles():
    f = lambda c: toma(c, 25, 12, 212, 212, modo="alambre")
    guardar("08-niveles", mosaico([[f("A_heroe"), f("A_movil"), f("A_lejano")],
                                   [f("B_heroe"), f("B_movil"), f("B_lejano")]]))


def L_poses():
    cols = ("B_pose_cierra", "B_heroe", "B_pose_abre")
    guardar("09-poses", mosaico([[toma(c, 35, 12, 212, 212, modo="alambre") for c in cols],
                                 [toma(c, 90, 5, 212, 212) for c in cols]]))


LAMINAS = dict(silueta=L_silueta, variantes=L_variantes, alambres=L_alambres, giro=L_giro, union=L_union,
               ventosas=L_ventosas, niveles=L_niveles, poses=L_poses)
for k in (pedir or LAMINAS):
    LAMINAS[k]()
if os.path.exists(OUT + "/_tmp.png"):
    os.remove(OUT + "/_tmp.png")
print("LISTO render")
