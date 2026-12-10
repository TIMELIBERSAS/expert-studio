# Láminas de evidencia del rig (≤ 640 px, Workbench). Lee /work/out/rig.blend y rig_heroe.npz (los escribe 01_rig.py).
# Uso: blender -b --factory-startup --offline-mode --python-exit-code 1 -t 4 -P /work/rig/02_laminas.py -- [nombres...]
# Nombres: esqueleto pesos reposo aleteo avance deformaciones tentaculo colisiones frecuencia movil. Sin nombres, todas.
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Vector

import rig_comun as C
import rig_anim as A

OUT = "/work/out/laminas"
os.makedirs(OUT, exist_ok=True)
pedir = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FONDO = np.array([0.93, 0.93, 0.94])
GRIS, TINTA = (0.62, 0.62, 0.64, 1), (0.08, 0.08, 0.10)
S = {}          # estado de la escena abierta


def abrir(nivel="heroe", blend=None, npz=None, analizar=None):
    """Abre el .blend de un rig. Los tres argumentos opcionales son para la V2 (06_laminas_v2.py)."""
    bpy.ops.wm.open_mainfile(filepath=blend or "/work/out/%s.blend" % ("rig" if nivel == "heroe" else "rig_" + nivel))
    esc = bpy.context.scene
    piezas = {k: bpy.data.objects["colibri_" + k] for k in C.PIEZAS if "colibri_" + k in bpy.data.objects}
    arm = bpy.data.objects["colibri_rig"]
    arm.animation_data.use_nla = False
    arm.animation_data.action = None
    G = (analizar or C.analizar)(piezas)
    G["arm"] = arm
    C.ejes(G, arm)
    D = np.load(npz or "/work/out/rig_%s.npz" % nivel)
    clips = {}
    for k in D.files:
        p = k.split("/")
        if p[0] == "clip":
            clips.setdefault(p[1], {}).setdefault(p[2], dict(quat=None, loc=None))[p[3]] = D[k]
    cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
    esc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.clip_start, cam.data.clip_end = 0.01, 50
    esc.camera = cam
    esc.view_settings.view_transform = "Standard"
    esc.render.film_transparent = True
    esc.render.image_settings.file_format = "PNG"
    esc.render.image_settings.color_mode = "RGBA"
    esc.render.engine = "BLENDER_WORKBENCH"
    esc.display.render_aa = "8"
    S.clear()
    S.update(esc=esc, piezas=piezas, arm=arm, G=G, D=D, clips=clips, cam=cam, nivel=nivel, textos={},
             nom=[str(x) for x in D["nombres"]], M=None)
    for o in piezas.values():
        o.color = GRIS
    C.posar(arm)


def leer(ruta):
    img = bpy.data.images.load(ruta, check_existing=False)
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


def sobre(px, fondo=FONDO):
    return px[..., :3] * px[..., 3:] + np.asarray(fondo) * (1 - px[..., 3:])


def toma(visibles, az, el, w, h, escala=1.08, centro=(0, 0, 0), modo="objeto", alfa=False, color=TINTA):
    """Render ortográfico. az=0 es el perfil del isotipo (pico a la derecha); az=90 mira al pico de frente."""
    esc, cam = S["esc"], S["cam"]
    vis = {o.name for o in visibles}
    for o in bpy.data.objects:
        if o.type in ("MESH", "FONT"):
            o.hide_render = o.name not in vis
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(centro) + d * 8
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = escala * max(1.0, w / h)
    esc.render.resolution_x, esc.render.resolution_y, esc.render.resolution_percentage = w, h, 100
    sh = esc.display.shading
    sh.light = "FLAT" if modo == "plano" else "STUDIO"
    sh.color_type = {"objeto": "OBJECT", "vertice": "VERTEX", "plano": "SINGLE"}[modo]
    sh.single_color = color
    sh.show_cavity = modo != "plano"
    sh.show_shadows = False
    sh.show_object_outline = False
    esc.render.filepath = OUT + "/_tmp.png"
    bpy.ops.render.render(write_still=True)
    px = leer(OUT + "/_tmp.png")
    return px if alfa else sobre(px)


def texto(s, alto=13):
    """Rótulo: máscara (alto, ancho) de un texto, renderizada con la fuente integrada."""
    if (s, alto) in S["textos"]:
        return S["textos"][(s, alto)]
    cu = bpy.data.curves.new("rotulo", "FONT")
    cu.body = s
    ob = bpy.data.objects.new("rotulo", cu)
    S["esc"].collection.objects.link(ob)
    ob.location = (60, 0, 0)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.view_layer.update()
    bb = np.array([ob.matrix_world @ Vector(c) for c in ob.bound_box])
    lo, hi = bb.min(0), bb.max(0)
    an = max(hi[0] - lo[0], 1e-3)
    linea_u = 1.15                                   # alto de línea en unidades de fuente (con descendentes)
    w, h = int(math.ceil(alto * an / linea_u)) + 6, alto + 4
    m = toma([ob], 0, 0, w, h, escala=linea_u * h / alto, centro=((lo[0] + hi[0]) / 2 + 60 - ob.location[0], 0, 0.3),
             modo="plano", alfa=True)[..., 3]
    bpy.data.objects.remove(ob)
    S["textos"][(s, alto)] = m
    return m


def rotular(img, s, x=4, y=3, alto=13, color=TINTA, caja=True):
    m = texto(s, alto)
    h, w = m.shape
    h, w = min(h, img.shape[0] - y), min(w, img.shape[1] - x)
    if h <= 0 or w <= 0:
        return img
    zona = img[y:y + h, x:x + w]
    if caja:
        zona[:] = zona * 0.25 + FONDO * 0.75
    zona[:] = zona * (1 - m[:h, :w, None]) + np.asarray(color) * m[:h, :w, None]
    return img


def mosaico(filas, sep=2):
    filas = [np.hstack([np.pad(t, ((0, 0), (0, sep), (0, 0)), constant_values=1) for t in f])[:, :-sep] for f in filas]
    an = max(f.shape[1] for f in filas)
    filas = [np.pad(f, ((0, sep), (0, an - f.shape[1]), (0, 0)), constant_values=1) for f in filas]
    return np.vstack(filas)[:-sep]


def pintar(ob, col):
    me = ob.data
    at = me.color_attributes.get("pintura") or me.color_attributes.new("pintura", "FLOAT_COLOR", "POINT")
    col = np.asarray(col, np.float32)
    if col.ndim == 1:
        col = np.repeat(col[None], len(me.vertices), 0)
    at.data.foreach_set("color", np.c_[col, np.ones(len(col), np.float32)].ravel())
    me.color_attributes.active_color = at
    me.update()


def rampa(x):
    """0 gris claro -> 0,5 ámbar -> 1 rojo."""
    x = np.clip(np.asarray(x, float), 0, 1)[:, None]
    a, b, c = np.array([0.55, 0.55, 0.58]), np.array([0.9, 0.55, 0.05]), np.array([0.75, 0.02, 0.02])
    return np.where(x < 0.5, a + (b - a) * x * 2, b + (c - b) * (x * 2 - 1))


def todas():
    return list(S["piezas"].values())


def pose_clip(**fot):
    C.posar(S["arm"], A.pose_de_clips(S["clips"], fot))


def huesos_visibles():
    """Un octaedro por hueso, agrupados por color."""
    G = S["G"]
    grupos = {"columna": (0.10, 0.10, 0.12, 1), "ala": (0.05, 0.25, 0.75, 1), "tentaculo": (0.85, 0.35, 0.05, 1),
              "cola": (0.10, 0.50, 0.25, 1)}
    out = []
    for g, color in grupos.items():
        V, F = [], []
        for nom, cab, col, *_ in G["huesos"]:
            clave = "ala" if nom.startswith("ala") else "tentaculo" if nom.startswith("tent") else "cola" if nom.startswith("cola") else "columna"
            if clave != g:
                continue
            cab, col = np.array(cab), np.array(col)
            d = col - cab
            L = np.linalg.norm(d)
            d /= L
            a = np.cross(d, [0, 1, 0])
            a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-6 else np.array([1.0, 0, 0])
            b = np.cross(d, a)
            r = min(0.011, 0.12 * L)
            o = len(V)
            V += [cab, col] + [cab + d * 0.15 * L + r * (math.cos(t) * a + math.sin(t) * b) for t in (0, math.pi / 2, math.pi, 1.5 * math.pi)]
            for k in range(4):
                F += [(o, o + 2 + k, o + 2 + (k + 1) % 4), (o + 1, o + 2 + (k + 1) % 4, o + 2 + k)]
        me = bpy.data.meshes.new("vis_" + g)
        me.from_pydata([tuple(v) for v in V], [], F)
        ob = bpy.data.objects.new("vis_" + g, me)
        ob.color = color
        S["esc"].collection.objects.link(ob)
        out.append(ob)
    return out


# ---------- láminas ----------

def L_esqueleto():
    hv = huesos_visibles()
    C.posar(S["arm"])
    tiles = []
    for az, el, rot in ((0, 0, "perfil"), (40, 15, "tres cuartos"), (90, 5, "de frente")):
        w, h = (260, 300) if az != 90 else (116, 300)
        m = toma(todas(), az, el, w, h, escala=1.02, centro=(0, 0, 0))
        m = FONDO * 0.5 + m * 0.5
        b = toma(hv, az, el, w, h, escala=1.02, centro=(0, 0, 0), alfa=True)
        tiles.append(rotular(m * (1 - b[..., 3:]) + b[..., :3] * b[..., 3:], rot))
    guardar("01-esqueleto", mosaico([tiles]))
    for o in hv:
        bpy.data.objects.remove(o)


def L_pesos():
    D, nom = S["D"], S["nom"]
    filas = []
    for juego, rot in (("Wauto", "auto"), ("Wfin", "codigo")):
        fila = []
        for hueso in ("ala_izq_hombro", "columna_01", "tentaculo_01", "tentaculo_05"):
            j = nom.index(hueso)
            for k, o in S["piezas"].items():
                pintar(o, rampa(D["%s/%s" % (juego, k)][:, j]))
            fila.append(rotular(toma(todas(), 35, 12, 158, 170, escala=1.0, modo="vertice"), "%s: %s" % (rot, hueso), alto=11))
        filas.append(fila)
    guardar("02-pesos", mosaico(filas))


def tira(nombre, clip, capas, n_fot, vista, escala=1.0, centro=(0, 0, 0)):
    N = len(next(iter(S["clips"][clip].values()))["quat"]) - 1
    tiles = []
    for i in range(8):
        f = int(round(i * N / 8)) if n_fot is None else n_fot[i]
        pose_clip(**{c: f for c in capas})
        tiles.append(rotular(toma(todas(), vista[0], vista[1], 158, 190, escala=escala, centro=centro), "f %d" % f, alto=11))
    C.posar(S["arm"])
    guardar(nombre, mosaico([tiles[:4], tiles[4:]]))


def L_reposo():
    tira("03-reposo-8-poses", "reposo", ("reposo",), None, (25, 10), escala=1.2, centro=(-0.02, 0, 0))


def L_aleteo():
    tira("04-aleteo-8-poses", "aleteo", ("aleteo",), None, (55, 18), escala=1.55, centro=(0.05, 0, 0.02))


def L_avance():
    tira("05-avance-8-poses", "avance", ("avance", "aleteo"), None, (20, 8), escala=1.1)


def medidor():
    if S["M"] is None:
        S["M"] = C.Medidor(S["G"], S["piezas"])
    return S["M"]


def L_deformaciones():
    """Poses de prueba con los pesos automáticos (arriba) y los corregidos (abajo); rojo = arista que cambia ≥ 25 %."""
    G, D, nom, P = S["G"], S["D"], S["nom"], S["piezas"]
    M = medidor()
    PR = C.poses_de_prueba(G)
    casos = [("alas_abajo", "hombro", (70, 20), 0.5, (0.02, 0, 0.0)),
             ("tentaculo_enrosca", "base tent.", (10, 0), 0.5, (0.08, 0, -0.17)),
             ("cuello", "cuello", (15, 5), 0.42, (0.2, 0, 0.06)),
             ("tentaculo_lateral", "ventosas", (150, -10), 0.42, (0.02, 0, -0.3))]
    filas = []
    for juego, rot in (("Wauto", "auto"), ("Wfin", "codigo")):
        for k, o in P.items():
            C.escribir_pesos(o, D["%s/%s" % (juego, k)], nom)
        fila = []
        for pose, zona, (az, el), esc_, cen in casos:
            _, V = M.medir(PR[pose])
            for k, o in P.items():
                pintar(o, rampa(M.por_vertice(k, V[k]) / 0.25 * 0.999))
            fila.append(rotular(toma(todas(), az, el, 158, 180, escala=esc_, centro=cen, modo="vertice"),
                                "%s: %s" % (rot, zona), alto=11))
        filas.append(fila)
    C.posar(S["arm"])
    guardar("06-deformaciones", mosaico(filas))


def linea(img, xs, ys, color, grosor=1):
    for i in range(len(xs) - 1):
        n = int(max(abs(xs[i + 1] - xs[i]), abs(ys[i + 1] - ys[i]))) * 2 + 2
        for t in np.linspace(0, 1, n):
            x, y = int(round(xs[i] + (xs[i + 1] - xs[i]) * t)), int(round(ys[i] + (ys[i + 1] - ys[i]) * t))
            img[max(0, y - grosor + 1):y + grosor, max(0, x - grosor + 1):x + grosor] = color


def grafica(w, h, series, titulo, ymin=None, ymax=None):
    """series: [(valores, color, rótulo)] sobre un eje x común."""
    img = np.ones((h, w, 3))
    todo = np.concatenate([np.asarray(s[0], float) for s in series])
    lo, hi = (todo.min() if ymin is None else ymin), (todo.max() if ymax is None else ymax)
    hi = hi if hi > lo else lo + 1
    x0, x1, y0, y1 = 34, w - 6, 20, h - 18
    linea(img, [x0, x0, x1], [y0, y1, y1], (0.5, 0.5, 0.5))
    if lo < 0 < hi:
        yz = y1 - (0 - lo) / (hi - lo) * (y1 - y0)
        linea(img, [x0, x1], [yz, yz], (0.8, 0.8, 0.8))
    for i, (v, color, rot) in enumerate(series):
        v = np.asarray(v, float)
        linea(img, np.linspace(x0, x1, len(v)), y1 - (v - lo) / (hi - lo) * (y1 - y0), color, 2)
        rotular(img, rot, x0 + 6 + i * 92, h - 15, alto=10, color=color, caja=False)
    rotular(img, titulo, 4, 2, alto=11, caja=False)
    rotular(img, "%.1f" % hi, 2, y0 - 2, alto=9, caja=False)
    rotular(img, "%.1f" % lo, 2, y1 - 10, alto=9, caja=False)
    return img


def L_tentaculo():
    """Método A (onda) frente a B (retardo) en el ciclo de avance: 8 poses superpuestas y curvas del último hueso."""
    G, D = S["G"], S["D"]
    N = A.N_AVANCE
    azul, naranja = (0.05, 0.25, 0.75), (0.85, 0.35, 0.05)
    filas = []
    for clave, rot in (("XA", "A onda"), ("XB", "B retardo")):
        X = D[clave]
        fila = []
        for (az, el), esc_, cen, w in (((0, 0), 0.8, (0.0, 0, -0.22), 180), ((90, 0), 0.8, (0.0, 0, -0.22), 130)):
            ac = np.zeros((230, w, 3))
            for i in range(8):
                f = i * N // 8
                C.posar(S["arm"], A.pose_avance(G, f / N, X[:, f]))
                ac += toma([S["piezas"]["cuerpo"], S["piezas"]["ventosas"]], az, el, w, 230, escala=esc_ * 230 / w if w < 230 else esc_, centro=cen)
            fila.append(rotular(ac / 8, "%s, 8 poses" % rot, alto=11))
        filas.append(fila)
    izq = mosaico(filas)
    XA, XB = D["XA"], D["XB"]
    with open("/work/out/medidas_rig_%s.json" % S["nivel"], encoding="utf-8") as fh:
        med = json.load(fh)["tentaculo"]
    cost = med["costura_B_por_ciclos_de_calentamiento"]
    g1 = grafica(326, 150, [(XA[-1, :, 0], azul, "A"), (XB[-1, :, 0], naranja, "B")], "giro local del hueso 8 (grados), 48 f")
    g2 = grafica(326, 150, [(XA[:, :, 0].sum(0), azul, "A"), (XB[:, :, 0].sum(0), naranja, "B")], "suma de giros de la cadena (grados)")
    ks = sorted(cost, key=int)
    g3 = grafica(326, 158, [([cost[k]["angulo_max_grados"] for k in ks], naranja, "B: ciclos " + " ".join(ks))],
                 "salto en la costura del bucle (grados)", ymin=0)
    der = np.vstack([g1, np.ones((2, 326, 3)), g2, np.ones((2, 326, 3)), g3])
    alto = max(izq.shape[0], der.shape[0])
    pad = lambda a: np.pad(a, ((0, alto - a.shape[0]), (0, 0), (0, 0)), constant_values=1)
    C.posar(S["arm"])
    guardar("07-tentaculo-metodos", np.hstack([pad(izq), np.ones((alto, 2, 3)), pad(der)]))


def L_colisiones():
    """Los ciclos no chocan fuera de la raíz del ala; aquí, la primera pose que sí choca al forzar cada
    movimiento (márgenes medidos por 01_rig.py). En rojo, los vértices a menos de 0,006 u de la otra pieza."""
    G, P = S["G"], S["piezas"]
    M = medidor()
    with open("/work/out/medidas_rig_%s.json" % S["nivel"], encoding="utf-8") as fh:
        mg = json.load(fh)["colisiones"]["margenes"]
    casos = [("alas_cerrando", lambda a: C.pose_alas(G, a - 3), ("ala_izq", "ala_der"), (90, 25), 0.8, (0, 0, 0.2), "alas cierran %d (+3)"),
             ("tentaculo_estirando_por_hueso", lambda a: C.pose_tentaculo(G, a + 4), ("cuerpo", "cola"), (200, 0), 0.62, (0, 0, -0.22), "tent. atras %d (+4)"),
             ("tentaculo_enroscando_por_hueso", lambda a: C.pose_tentaculo(G, a), ("cuerpo", "cuerpo"), (0, 0), 0.62, (0.05, 0, -0.22), "tent. enrosca %d"),
             ("alas_bajando", lambda a: C.pose_alas(G, a), ("ala_izq", "ala_der"), (90, -20), 1.3, (0.2, 0, -0.2), "alas bajan %d")]
    tiles = []
    for clave, pose, (pa, pb), (az, el), esc_, cen, rot in casos:
        a = mg[clave]["grados"]
        if a is None:
            continue
        C.posar(S["arm"], pose(a))
        V = {k: C.evaluadas(o) for k, o in P.items()}
        for k, o in P.items():
            c = np.zeros(len(V[k]))
            otro = pb if k == pa else pa if k == pb else None
            if otro and otro != k:
                c = (np.abs(C.distancia_firmada(C.bvh(V[otro], M.C[otro]), V[k])) < 0.006).astype(float)
                if k.startswith("ala"):
                    c *= G["u_" + k] > 0.2
            pintar(o, rampa(c * 0.999))
        tiles.append(rotular(toma(todas(), az, el, 158, 200, escala=esc_, centro=cen, modo="vertice"), rot % a, alto=10))
    C.posar(S["arm"])
    guardar("08-colisiones", mosaico([tiles]))


def L_fallos():
    """Primeros planos, con los pesos finales, de lo que el rig no puede arreglar sin cambiar la malla."""
    G, P = S["G"], S["piezas"]
    M = medidor()
    with open("/work/out/medidas_rig_%s.json" % S["nivel"], encoding="utf-8") as fh:
        col = json.load(fh)["colisiones"]
    PR = C.poses_de_prueba(G)
    casos = [(C.pose_alas(G, 100), "hombro, ala a 100", (215, 45), 0.5, (0.06, 0, 0.0)),
             (C.pose_alas(G, 100), "hombros de frente", (90, 12), 0.5, (0.06, 0, 0.0)),
             (PR["cuello"], "cuello 18 + cabeza 14", (0, 10), 0.45, (0.17, 0, 0.07)),
             (C.pose_tentaculo(G, 12), "tentaculo 12 y cola", (0, 0), 0.7, (-0.02, 0, -0.25))]
    tiles = []
    for pose, rot, (az, el), esc_, cen in casos:
        _, V = M.medir(pose)
        arbol = C.bvh(V["cuerpo"], M.C["cuerpo"])
        for k, o in P.items():
            c = M.por_vertice(k, V[k]) / 0.25 * 0.999
            if k in ("cola", "ala_izq", "ala_der"):          # rojo: vértices de la pieza metidos en el cuerpo
                c = np.maximum(c, C.dentro(arbol, V[k]) * 0.999)
            pintar(o, rampa(c))
        tiles.append(rotular(toma(todas(), az, el, 158, 200, escala=esc_, centro=cen, modo="vertice"), rot, alto=10))
    C.posar(S["arm"])
    guardar("11-fallos-que-pide-la-malla", mosaico([tiles]))


def L_frecuencia():
    """Aleteo a distintas frecuencias: 4 fotogramas seguidos sin desenfoque, un fotograma con desenfoque
    (media de 12 subpasos con el obturador abierto todo el fotograma) y abanico de poses fijas."""
    G = S["G"]
    vista = dict(az=60, el=18, w=126, h=126, escala=1.25)

    def ala(fase, **kw):
        C.posar(S["arm"], A.pose_aleteo(G, fase % 1.0))
        v = dict(vista, **kw)
        return toma(todas(), v["az"], v["el"], v["w"], v["h"], escala=v["escala"])

    filas = []
    for hz, fps in ((3, 24), (12, 60), (40, 60)):
        fila = [rotular(ala(k * hz / fps), "%d Hz a %d fps, f%d" % (hz, fps, k) if k == 0 else "f%d" % k, alto=10) for k in range(4)]
        fila.append(rotular(np.mean([ala((1 + s / 12) * hz / fps) for s in range(12)], axis=0), "f1 con desenfoque", alto=10))
        filas.append(fila)
    fila = []
    for n_, kw, rot in ((5, {}, "abanico de 5"), (9, {}, "abanico de 9"), (5, dict(az=90, el=10), "abanico de 5, frente"),
                        (9, dict(az=90, el=10), "abanico de 9, frente")):
        fila.append(rotular(np.mean([ala(0.5 * k / (n_ - 1), **kw) for k in range(n_)], axis=0), rot, alto=10))
    fila.append(rotular(np.mean([ala((1 + s / 12) * 40 / 60, az=90, el=10) for s in range(12)], axis=0), "40 Hz, desenfoque", alto=10))
    filas.append(fila)
    C.posar(S["arm"])
    guardar("09-aleteo-frecuencia", mosaico(filas))


def L_movil():
    """El mismo script sobre la malla móvil: mismas poses, héroe arriba y móvil abajo."""
    filas = []
    for nivel in ("heroe", "movil"):
        if S.get("nivel") != nivel:
            abrir(nivel)
        fila = []
        for clip, capas, f, (az, el) in (("reposo", ("reposo",), 24, (25, 10)), ("aleteo", ("aleteo",), 4, (55, 18)),
                                         ("avance", ("avance", "aleteo"), 12, (20, 8)), ("avance", ("avance", "aleteo"), 36, (200, 8))):
            pose_clip(**{c: f for c in capas})
            fila.append(rotular(toma(todas(), az, el, 158, 180, escala=1.15), "%s: %s f%d" % (nivel, clip, f), alto=10))
        filas.append(fila)
    guardar("10-heroe-y-movil", mosaico(filas))


LAMINAS = dict(esqueleto=L_esqueleto, pesos=L_pesos, reposo=L_reposo, aleteo=L_aleteo, avance=L_avance,
               deformaciones=L_deformaciones, tentaculo=L_tentaculo, colisiones=L_colisiones,
               frecuencia=L_frecuencia, fallos=L_fallos, movil=L_movil)
if __name__ == "__main__":      # 06_laminas_v2.py importa este archivo para reutilizar sus funciones
    for k in (pedir or LAMINAS):
        if S.get("nivel") != "heroe" or k in ("deformaciones",):
            abrir("heroe")          # «deformaciones» cambia los pesos: se parte siempre de un archivo limpio
        LAMINAS[k]()
        if k == "deformaciones":
            S.clear()
    if os.path.exists(OUT + "/_tmp.png"):
        os.remove(OUT + "/_tmp.png")
    print("LISTO laminas")
