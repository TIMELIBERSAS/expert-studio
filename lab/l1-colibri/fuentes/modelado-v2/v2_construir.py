# ES-0019 · Construye el colibrí V2 (héroe, móvil, lejano), lo exporta a GLB, mide y prueba poses.
# Uso: blender -b -t 4 --factory-startup --offline-mode --python-exit-code 1 -P /work/v2/v2_construir.py -- [rapido]
#   «rapido» solo construye y exporta héroe y móvil (para iterar): no mide poses ni guarda el JSON ni el .blend.
# Si existe out/glb/colibri_v2_heroe_cristal-r1.glb (ronda 1) también lo importa y lo suelda, para comparar.
import json
import math
import os
import struct
import sys
import time

sys.path.insert(0, "/work/v2")
sys.path.insert(0, "/work")
import numpy as np
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import colibri_malla as M1
import v2_malla as V

OUT = "/work/v2/out"
os.makedirs(OUT + "/glb", exist_ok=True)
RAPIDO = "rapido" in sys.argv
t0 = time.time()
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)
esc = bpy.context.scene
D = M1.leer()
E = V.Espina(D)
NIVEL = dict(heroe=2, movil=1, lejano=0)
# ventosa: aro (radio, altura) en radios; la cresta queda a ras de la piel y el cuenco lo hace el propio cuerpo
# (el último punto cierra el aro por debajo, enterrado: cada ventosa es un volumen cerrado)
PERFIL_V = [(1.04, -0.30), (0.94, -0.10), (0.76, 0.0), (0.64, -0.05), (0.56, -0.18), (0.50, -0.50), (0.78, -0.66)]
SEG_V = 10
HOYO, R_HOYO = 0.50, 1.45        # profundidad y radio del cuenco que se hunde en el cuerpo, en radios
# acuerdo ala-cuerpo: a menos de K_FIL de la piel el ala se ensancha (hasta R_FIL en la piel) y entra en el
# cuerpo con poca pendiente; por dentro sigue su camino sin plegarse sobre la piel
K_FIL, R_FIL = 12.0 * V.S, 10.0 * V.S
SOLDAR = [1e-6, 1e-5, 1e-4, 1e-3]      # distancias de soldadura con las que se comprueba el volumen de cristal

# ---------- jaulas de reposo y atlas UV (una sola vez) ----------
JC, DAT = V.jaula_cuerpo(D, E)
JA = {1: V.jaula_ala(D, 1), -1: V.jaula_ala(D, -1)}
JV = V.Jaula()
NP = len(PERFIL_V)
for n, an in enumerate(DAT["anclas"]):
    o = len(JV.X)
    for s in range(SEG_V):
        for k in range(NP):
            JV.v((0, 0, 0), 6, an["t"])
    pf = PERFIL_V + PERFIL_V[:1]
    lv = np.r_[0, np.cumsum([math.hypot(pf[k + 1][0] - pf[k][0], pf[k + 1][1] - pf[k][1]) for k in range(NP)])]
    uv = lambda s, k: (an["r"] * 2 * math.pi * 0.78 * s / SEG_V, an["r"] * lv[k])   # isla rectangular: giro × perfil
    for s in range(SEG_V):
        s2 = (s + 1) % SEG_V
        for k in range(NP):
            k2 = (k + 1) % NP
            JV.cara([o + s * NP + k, o + s2 * NP + k, o + s2 * NP + k2, o + s * NP + k2],
                    [uv(s, k), uv(s + 1, k), uv(s + 1, k + 1), uv(s, k + 1)], "v%02d" % n)
JAULAS = dict(cuerpo=JC, ala_izq=JA[1], ala_der=JA[-1], ventosas=JV)
V.empaquetar(JAULAS)
MAT = bpy.data.materials.new("mat_colibri")
MAT.diffuse_color = (0.55, 0.55, 0.55, 1)
MAT_T = bpy.data.materials.new("mat_tentaculo")      # ranura propia: translucidez selectiva del tentáculo
MAT_T.diffuse_color = (0.5, 0.55, 0.62, 1)
LADO = dict(ala_izq=1, ala_der=-1)


def coleccion(nombre):
    c = bpy.data.collections.new(nombre)
    esc.collection.children.link(c)
    return c


def objeto(nombre, J, X3, col, grupos=None):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(p) for p in X3], [], J.F)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    capa = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        por_v = dict(zip(J.F[p.index], J.UV[p.index]))
        for li in p.loop_indices:
            capa.data[li].uv = por_v[me.loops[li].vertex_index]
    if J is JV:
        me.materials.append(MAT_T)
    else:
        me.materials.append(MAT)
        if J is JC:
            me.materials.append(MAT_T)
            for p in me.polygons:
                p.material_index = 1 if J.isla[p.index] == "tentaculo" else 0
    ob = bpy.data.objects.new(nombre, me)
    col.objects.link(ob)
    for g, w in (grupos or {}).items():
        vg = ob.vertex_groups.new(name=g)
        for i, x in enumerate(w):
            if x > 1e-4:
                vg.add([i], float(x), "REPLACE")
    return ob


def subdividir(ob, nivel):
    if nivel:
        m = ob.modifiers.new("sub", "SUBSURF")
        m.levels = m.render_levels = nivel
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        ob.modifiers.clear()
        viejo, ob.data = ob.data, me
        bpy.data.meshes.remove(viejo)
    ob.data.shade_smooth()


def esquinas(ob):
    """En cada esquina de la lente del ala hay un vértice con solo dos caras (una por hoja) que comparten dos
    aristas. Si el exportador las parte por la otra diagonal salen dos triángulos idénticos y quien importe y
    suelde pierde uno. Se parten aquí por la diagonal que pasa por la esquina. Devuelve cuántas caras partió."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n = 0
    for v in [v for v in bm.verts if len(v.link_faces) == 2]:
        for f in list(v.link_faces):
            if len(f.verts) == 4:
                vs = list(f.verts)
                bmesh.utils.face_split(f, v, vs[(vs.index(v) + 2) % 4])
                n += 1
    bm.to_mesh(ob.data)
    bm.free()
    return n


def coords(ob):
    a = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", a)
    return a.reshape(-1, 3)


def poner(ob, X):
    ob.data.vertices.foreach_set("co", np.asarray(X, float).ravel())
    ob.data.update()


def normales(ob):
    a = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("normal", a)
    return a.reshape(-1, 3)


def pesos(ob, grupo):
    w = np.zeros(len(ob.data.vertices))
    if grupo in ob.vertex_groups:
        gi = ob.vertex_groups[grupo].index
        for v in ob.data.vertices:
            for g in v.groups:
                if g.group == gi:
                    w[v.index] = g.weight
    return w


def arbol(ob, caras=None):
    P = [p.vertices[:] for p in ob.data.polygons]
    if caras is not None:
        P = [P[i] for i in caras]
    return BVHTree.FromPolygons([tuple(c) for c in coords(ob)], P, epsilon=0.0)


class Piel:
    """Piel de un objeto: distancia con signo (positiva por fuera) y normal suave en el punto más cercano."""

    def __init__(self, ob):
        self.X, self.N = coords(ob), normales(ob)
        self.P = [p.vertices[:] for p in ob.data.polygons]
        self.t = BVHTree.FromPolygons([tuple(c) for c in self.X], self.P, epsilon=0.0)

    def cerca(self, p, alcance):
        loc, nb, i, dist = self.t.find_nearest(Vector(p), alcance)
        if loc is None:
            return None
        loc, nb = np.array(loc), np.array(nb)
        vs = list(self.P[i])
        w = 1.0 / (np.linalg.norm(self.X[vs] - loc, axis=1) + 1e-7)
        ns = (self.N[vs] * w[:, None]).sum(0)
        return (dist if (np.asarray(p) - loc) @ nb >= 0 else -dist), nb, ns / np.linalg.norm(ns)


def roce(ala, piel):
    """Caras del ala casi apoyadas en la piel del cuerpo (a menos de 1 u y a menos de 12 grados de ella): es lo
    que produce la mancha ruidosa. También las caras de área nula."""
    n = par = opu = 0
    for p in ala.data.polygons:
        r = piel.cerca(p.center, 1.0 * V.S)
        if r is None:
            continue
        n += 1
        c = float(np.dot(r[1], np.array(p.normal)))
        if abs(c) > math.cos(math.radians(12)):
            par += 1
            opu += c < 0
    ar_ = np.array([p.area for p in ala.data.polygons])
    return dict(caras_a_menos_de_1u_de_la_piel=n, de_ellas_casi_paralelas=par, de_ellas_con_normal_opuesta=int(opu),
                caras_area_menor_1e_8=int((ar_ < 1e-8).sum()))


def fundir(ala, piel, nivel=None, mover=True):
    """Unión ala-cuerpo. El ala atraviesa la piel sin plegarse sobre ella: cerca de la piel se ensancha en un
    acuerdo (cada vértice se aparta a lo largo de la piel, a su misma altura sobre ella) y cruza con poca
    pendiente; la normal del ala se funde con la normal suave del cuerpo junto al cruce."""
    X = coords(ala)
    n = len(X)
    med = None
    if mover:
        N = normales(ala)
        zona = 1 - V.ss((V.envergadura_s(V.de3(X)) - 45.0) / 25.0)       # solo la raíz
        Y, dentro, movidos = X.copy(), 0, 0
        for i in range(n):
            if zona[i] <= 0:
                continue
            r = piel.cerca(X[i], 4 * K_FIL)
            if r is None:
                continue
            d, nb, _ = r
            dentro += d < 0
            if d >= K_FIL:
                continue
            x = d / K_FIL
            f = R_FIL * (1 - x) ** 3 if x >= -0.25 else R_FIL * 1.25 ** 3 * (1 - float(V.ss(-x - 0.25)))
            p = X[i] + zona[i] * f * (N[i] - (N[i] @ nb) * nb)
            for _ in range(2):                      # vuelve a su altura sobre la piel (la piel es curva)
                r2 = piel.cerca(p, 4 * K_FIL)
                if r2 is None:
                    break
                p = p - (r2[0] - d) * r2[1]
            Y[i] = p
            movidos += 1
        # ningún vértice puede acabar encima de otro (daría un triángulo nulo al soldar): el que lo haga vuelve
        kd = KDTree(n)
        for i in range(n):
            kd.insert(Y[i], i)
        kd.balance()
        vuelven = sorted({j for i in range(n) for _, j, _ in kd.find_range(Y[i], 2e-4) if j != i})
        for j in vuelven:
            print("ACUERDO vértice devuelto", ala.name, j, np.round(V.de3([X[j]])[0], 1).tolist(),
                  np.round(V.de3([Y[j]])[0], 1).tolist())
            Y[j] = X[j]
        poner(ala, Y)
        X = Y
        med = dict(vertices=n, vertices_dentro_del_cuerpo=int(dentro), vertices_del_acuerdo=movidos,
                   vertices_devueltos_por_coincidir=len(vuelven), **roce(ala, piel))
    N = normales(ala)
    for i in range(n):
        r = piel.cerca(X[i], 2 * K_FIL)
        if r is None:
            continue
        w = 1.0 if r[0] < 0 else 1.0 - float(V.ss(r[0] / (0.7 * K_FIL)))
        if w > 0:
            v = w * r[2] + (1 - w) * N[i]
            N[i] = v / np.linalg.norm(v)
    ala.data.normals_split_custom_set_from_vertices([tuple(x) for x in N])
    return med


def dobles(ob, dist=1e-5):
    """Vértices distintos de la malla que caen en el mismo sitio (un importador los soldaría y cambiaría la topología)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    tm = bmesh.ops.find_doubles(bm, verts=bm.verts, dist=dist)["targetmap"]
    for a, b in list(tm.items())[:6]:
        print("DOBLES", ob.name, a.index, b.index, np.round(V.de3([list(a.co)])[0], 2).tolist(),
              "comparten cara" if set(a.link_faces) & set(b.link_faces) else "sin cara común",
              "comparten arista" if any(b in e.verts for e in a.link_edges) else "")
    n = len(tm)
    bm.free()
    return n


def soldado(ruta):
    """Lo que encuentra quien importa el GLB y suelda vértices por distancia: aristas abiertas (1 cara), de no
    variedad (más de 2) y sueltas, para cada distancia de SOLDAR. Sin soldar, el GLB siempre sale «abierto»
    porque el formato parte los vértices en las costuras de UV y de normales."""
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=ruta)
    nuevos = [o for o in bpy.data.objects if o not in antes]
    r = {}
    for dist in [0.0] + SOLDAR:
        ab = nv = su = ca = 0
        for o in nuevos:
            if o.type != "MESH":
                continue
            bm = bmesh.new()
            bm.from_mesh(o.data)
            if dist:
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
            k = np.array([len(e.link_faces) for e in bm.edges])
            ab, nv, su, ca = ab + int((k == 1).sum()), nv + int((k > 2).sum()), su + int((k == 0).sum()), ca + len(bm.faces)
            if not dist and "-r1" not in ruta:
                for f in bm.faces:
                    le = [e.calc_length() for e in f.edges]
                    if min(le) < 2e-4 or f.calc_area() < 1e-10:
                        print("SOLDADO cara nula", o.name, "aristas", ["%.2e" % x for x in le], "area %.2e" % f.calc_area(),
                              [np.round(V.de3([list(o.matrix_world @ v.co)])[0], 2).tolist() for v in f.verts])
            bm.free()
        r["sin_soldar" if not dist else "%g" % dist] = dict(aristas_abiertas=ab, aristas_no_variedad=nv,
                                                             aristas_sueltas=su, caras=ca)
    for o in nuevos:
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o)
        if me is not None:
            bpy.data.meshes.remove(me)
    return r


def cristal(obs):
    """Variante para vidrio: cuerpo y alas unidos por booleana exacta en UN volumen cerrado, sin caras internas.
    Pierde los cuadriláteros limpios en la costura; sirve para materiales con transmisión, no para animar."""
    col = coleccion("V2_cristal")
    c = bpy.data.objects.new("colibri_cristal", LISO["V2_heroe"])     # cuerpo con cuencos y sin aros de ventosa
    col.objects.link(c)
    for nom in LADO:
        m = c.modifiers.new(nom, "BOOLEAN")
        m.operation, m.solver, m.object = "UNION", "EXACT", obs[nom]
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(c.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    c.modifiers.clear()
    c.data = me
    # la booleana deja vértices duplicados y caras nulas en la costura: se sueldan aquí, antes de exportar,
    # para que quien importe y suelde a una distancia menor o igual no cambie la topología
    # y se triangula aquí, para que la triangulación del archivo sea la que se ha comprobado
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(6):
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=SOLDAR_CRISTAL)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=SOLDAR_CRISTAL)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        if min(e.calc_length() for e in bm.edges) >= SOLDAR_CRISTAL:
            break
    print("MEDIDA cristal arista más corta %.2e" % min(e.calc_length() for e in bm.edges))
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    return dict(cristal=c)


SOLDAR_CRISTAL = 2e-4


def armar(nombre, nivel):
    """Colibrí en reposo a un nivel de subdivisión: cuerpo, alas, pivotes y (héroe) ventosas."""
    col = coleccion(nombre)
    obs = {}
    par, tt = np.array(JC.parte), np.array(JC.t)
    cu = objeto("cuerpo_" + nombre, JC, V.a3(XA["cuerpo"] if nivel else JC.X), col,
                grupos=dict(prueba_cuello=V.peso_cuello(par, tt), prueba_cabeza=V.peso_cabeza(par, tt),
                            prueba_tentaculo=np.where(par == 1, (tt - 20) / 20.0, 0.0),
                            cola=np.isin(par, (2, 3, 4)).astype(float)))
    subdividir(cu, nivel)
    obs["cuerpo"] = cu
    for nom, lado in LADO.items():
        J = JA[lado]
        ob = objeto("%s_%s" % (nom, nombre), J, V.a3(XA[nom] if nivel else J.X), col)
        subdividir(ob, nivel)
        ESQ[nombre] = ESQ.get(nombre, 0) + esquinas(ob)
        # peso de prueba leído de la geometría final (antes del acuerdo): depende solo de la distancia a la raíz
        vg = ob.vertex_groups.new(name="prueba_aleteo")
        for i, x in enumerate(V.peso_aleteo(V.envergadura_s(V.de3(coords(ob))))):
            vg.add([i], float(x), "REPLACE")
        obs[nom] = ob
        piv = bpy.data.objects.new("pivote_%s_%s" % (nom, nombre), None)
        piv.empty_display_type, piv.empty_display_size = "ARROWS", 0.05
        piv.location = V.a3([V.pivote_ala(lado)])[0]
        piv.rotation_euler = (0.0, -math.atan2(-V.CUERDA[1], V.CUERDA[0]), 0.0)    # su +X local es la bisagra
        col.objects.link(piv)
        obs["pivote_" + nom] = piv
    if nivel >= 2:
        anc = DAT["anclas"]
        liso = arbol(cu)
        X, N = coords(cu), normales(cu)
        Xv = np.zeros((len(JV.X), 3))
        desp = np.zeros(len(X))
        for n, a in enumerate(anc):
            p, nn, r = V.a3([a["p"]])[0], V.a3([a["p"] + a["n"]])[0] - V.a3([a["p"]])[0], a["r"] * V.S
            nn = nn / np.linalg.norm(nn)
            h = liso.ray_cast(Vector(p + nn * 2 * r), Vector(-nn), 6 * r)
            if h[0] is not None:
                p = np.array(h[0])
            e1 = np.cross(nn, (0.3, 0.5, 0.8))
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(nn, e1)
            for s in range(SEG_V):
                f = 2 * math.pi * s / SEG_V
                for k, (rho, alt) in enumerate(PERFIL_V):
                    o = p + rho * r * (math.cos(f) * e1 + math.sin(f) * e2)
                    h = liso.ray_cast(Vector(o + nn * 2 * r), Vector(-nn), 6 * r)
                    Xv[(n * SEG_V + s) * NP + k] = (np.array(h[0]) if h[0] is not None else o) + nn * alt * r
            d = X - p
            eje = d @ nn
            rho = np.linalg.norm(d - eje[:, None] * nn, axis=1) / r
            m = (rho < R_HOYO) & (np.abs(eje) < 1.5 * r)
            desp[m] = np.minimum(desp[m], -HOYO * r * 0.5 * (1 + np.cos(math.pi * rho[m] / R_HOYO)))
        poner(cu, X + N * desp[:, None])
        ob = objeto("ventosas_" + nombre, JV, Xv, col, grupos=dict(prueba_tentaculo=(np.array(JV.t) - 20) / 20.0,
                                                                   ventosas=np.ones(len(JV.X))))
        ob.data.shade_smooth()
        rv = M1.revisar(ob)
        AUTO[nombre] = dict(autocruces_cuerpo_sin_ventosas=autocruces(cu),
                            ventosas=dict(cantidad=len(anc), triangulos=rv["triangulos"], vertices=rv["vertices"],
                                          aristas_abiertas=rv["aristas_abiertas"],
                                          aristas_no_variedad=rv["aristas_no_variedad"]))
        LISO[nombre] = cu.data.copy()
        # el rig pide menos mallas: las ventosas pasan a ser cáscaras cerradas dentro de «cuerpo» (grupo «ventosas»)
        with bpy.context.temp_override(active_object=cu, object=cu, selected_objects=[cu, ob],
                                       selected_editable_objects=[cu, ob]):
            bpy.ops.object.join()
    else:
        AUTO[nombre] = dict(autocruces_cuerpo_sin_ventosas=autocruces(cu))
    piel = Piel(cu)
    SOLAPE[nombre] = {nom: fundir(obs[nom], piel) for nom in LADO}
    return obs


SOLAPE, AUTO, LISO, ESQ = {}, {}, {}, {}


def posar(nombre, base, pose, nivel, normales_union=False):
    """Copia de un colibrí en reposo deformada SOLO con los pesos de prueba (lo que haría un esqueleto)."""
    pose = dict(V.POSE0, **{k: float(v) for k, v in pose.items()})
    col = coleccion(nombre)
    obs = {}
    for k, ob in base.items():
        c = ob.copy()
        if ob.data:
            c.data = ob.data.copy()
        c.name = "%s_%s" % (k, nombre)
        col.objects.link(c)
        obs[k] = c
        if k == "cuerpo":
            X = V.posar_puntos(V.de3(coords(c)), pesos(c, "prueba_cuello"), 20 + 20 * pesos(c, "prueba_tentaculo"), DAT,
                               pose, pesos(c, "prueba_cabeza"))
            poner(c, V.a3(X))
        elif k in LADO:
            poner(c, V.a3(V.posar_ala(V.de3(coords(c)), pesos(c, "prueba_aleteo"), LADO[k], pose)))
    if normales_union:
        piel = Piel(obs["cuerpo"])
        for nom in LADO:
            fundir(obs[nom], piel, mover=False)
    return col, obs


def borrar(col):
    for x in list(col.objects):
        bpy.data.objects.remove(x)
    bpy.data.collections.remove(col)


def compensar(J, vueltas=2):
    """La subdivisión encoge la jaula (alas y puntas pierden silueta). Se corrige la jaula hasta que la
    superficie subdividida pase por los puntos diseñados. Devuelve (jaula corregida, residuo por vuelta en u)."""
    X0 = np.array(J.X)
    X, res_ = X0.copy(), []
    for _ in range(vueltas + 1):
        col = coleccion("tmp_comp")
        ob = objeto("tmp_comp", J, V.a3(X), col)
        subdividir(ob, 2)
        L = V.de3(coords(ob)[:len(X0)])
        borrar(col)
        res_.append(round(float(np.linalg.norm(X0 - L, axis=1).max()), 3))
        if len(res_) <= vueltas:
            X = X + (X0 - L)
    return X, res_


XA, RESIDUO = {}, {}
for _k, _J in (("cuerpo", JC), ("ala_izq", JA[1]), ("ala_der", JA[-1])):
    XA[_k], RESIDUO[_k] = compensar(_J)
print("MEDIDA compensacion", json.dumps(RESIDUO))


def leer_glb(ruta):
    with open(ruta, "rb") as f:
        b = f.read()
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    acc = j.get("accessors", [])
    pr = [p for m in j.get("meshes", []) for p in m["primitives"]]
    return dict(bytes=len(b), mallas=len(j.get("meshes", [])), primitivas=len(pr), materiales=len(j.get("materials", [])),
                nodos=[n.get("name") for n in j.get("nodes", [])],
                triangulos=sum(acc[p["indices"]]["count"] for p in pr) // 3,
                vertices_gpu=sum(acc[p["attributes"]["POSITION"]]["count"] for p in pr),
                todas_con_normal=all("NORMAL" in p["attributes"] for p in pr),
                todas_con_uv=all("TEXCOORD_0" in p["attributes"] for p in pr),
                extensiones=j.get("extensionsUsed", []),
                caja_min=np.min([acc[p["attributes"]["POSITION"]]["min"] for p in pr], 0).round(4).tolist(),
                caja_max=np.max([acc[p["attributes"]["POSITION"]]["max"] for p in pr], 0).round(4).tolist())


def exportar(obs, nombre, sufijo):
    for ob in esc.objects:
        ob.select_set(False)
    for k, ob in obs.items():
        ob.name = k
        if ob.data:
            ob.data.name = k
        ob.select_set(True)
    ruta = "%s/glb/%s.glb" % (OUT, nombre)
    bpy.ops.export_scene.gltf(filepath=ruta, export_format="GLB", use_selection=True, export_apply=False,
                              export_animations=False, export_morph=False, export_skins=False, export_yup=True,
                              export_normals=True, export_texcoords=True,
                              export_draco_mesh_compression_enable=False)
    for k, ob in obs.items():
        ob.name = "%s_%s" % (k, sufijo)
        if ob.data:
            ob.data.name = "%s_%s" % (k, sufijo)
    return leer_glb(ruta)


def uv_medida(obs):
    """Rango del UV por objeto y solape entre objetos, rasterizando las caras a 512 px."""
    r, n = {}, 512
    cuenta = np.zeros((n, n), np.int16)
    for k, ob in obs.items():
        if ob.type != "MESH":
            continue
        a = np.empty(len(ob.data.loops) * 2)
        ob.data.uv_layers.active.data.foreach_get("uv", a)
        a = a.reshape(-1, 2)
        masc = np.zeros((n, n), bool)
        area = 0.0
        for p in ob.data.polygons:
            q = a[list(p.loop_indices)] * n
            area += 0.5 * abs(float(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]))) / n / n
            lo, hi = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int)
            xs, ys = np.meshgrid(np.arange(max(lo[0], 0), min(hi[0], n)) + .5, np.arange(max(lo[1], 0), min(hi[1], n)) + .5)
            if xs.size == 0:
                continue
            ins = np.ones(xs.shape, bool)
            sg = np.sign(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])) or 1.0
            for i in range(len(q)):
                p0, p1 = q[i], q[(i + 1) % len(q)]
                ins &= sg * ((p1[0] - p0[0]) * (ys - p0[1]) - (p1[1] - p0[1]) * (xs - p0[0])) >= 0
            masc[ys[ins].astype(int), xs[ins].astype(int)] = True
        cuenta += masc
        r[k] = dict(esquinas=len(a), u=[round(float(a[:, 0].min()), 4), round(float(a[:, 0].max()), 4)],
                    v=[round(float(a[:, 1].min()), 4), round(float(a[:, 1].max()), 4)], area_uv=round(area, 4))
    r["_atlas"] = dict(pixeles=n, ocupacion=round(float((cuenta > 0).mean()), 4),
                       pixeles_compartidos_entre_objetos=int((cuenta > 1).sum()))
    return r


def cruces(ob1, ob2, c1=None, c2=None):
    return len(arbol(ob1, c1).overlap(arbol(ob2, c2)))


def autocruces(ob):
    vs = [frozenset(p.vertices) for p in ob.data.polygons]
    t = arbol(ob)
    return sum(1 for a, b in t.overlap(t) if a < b and not (vs[a] & vs[b]))


def caras_rigidas(ob, grupo, minimo=0.999):
    w = pesos(ob, grupo)
    return [p.index for p in ob.data.polygons if all(w[i] >= minimo for i in p.vertices)]


def estiramiento(o0, o1):
    """Cambio de longitud de cada arista entre el reposo y la pose (1 = igual) y cuántas cambian más de un 25 %."""
    v0, v1 = coords(o0), coords(o1)
    ed = np.array([e.vertices[:] for e in o0.data.edges])
    l0 = np.linalg.norm(v0[ed[:, 0]] - v0[ed[:, 1]], axis=1)
    l1 = np.linalg.norm(v1[ed[:, 0]] - v1[ed[:, 1]], axis=1)
    q = l1[l0 > 1e-9] / l0[l0 > 1e-9]
    return dict(aristas=int(len(q)), aristas_fuera_25=int(((q < 0.75) | (q > 1.25)).sum()),
                arista_min=round(float(q.min()), 3), arista_p1=round(float(np.percentile(q, 1)), 3),
                arista_p99=round(float(np.percentile(q, 99)), 3), arista_max=round(float(q.max()), 3))


res = dict(blender=bpy.app.version_string, niveles=[], poses={},
           jaula=dict(caras={k: len(J.F) for k, J in JAULAS.items()},
                      vertices={k: len(J.X) for k, J in JAULAS.items()}),
           oblicuidad_espina_grados=round(E.obl, 1), compensacion_residuo_u=RESIDUO,
           pivotes_escena={k: [round(float(x), 4) for x in V.a3([V.pivote_ala(l)])[0]] for k, l in LADO.items()},
           bisagra_ala_direccion_escena=[round(float(V.CUERDA[0]), 4), 0.0, round(float(-V.CUERDA[1]), 4)],
           peso_aleteo=dict(desde_u=V.S0_ALA, hasta_u=V.S0_ALA + V.L_ALA, bisagra_u=V.S_BIS, bajo_la_hoja_u=V.ETA_BIS),
           articulaciones_escena=dict(cuello=[round(float(x), 4) for x in V.a3([DAT["art_cuello"]])[0]],
                                      cabeza=[round(float(x), 4) for x in V.a3([DAT["art_cabeza"]])[0]]))

# ---------- 1. niveles ----------
REPOSO = {}
for nivel in (["heroe", "movil"] if RAPIDO else ["heroe", "movil", "lejano"]):
    obs = armar("V2_" + nivel, NIVEL[nivel])
    REPOSO[nivel] = obs
    rev = {k: M1.revisar(o) for k, o in obs.items() if o.type == "MESH"}
    g = exportar(obs, "colibri_v2_" + nivel, "V2_" + nivel)
    r = dict(nivel=nivel, subdivision=NIVEL[nivel], glb=g, uv=uv_medida(obs),
             triangulos=sum(v["triangulos"] for v in rev.values()), vertices=sum(v["vertices"] for v in rev.values()),
             cuads=sum(v["cuads"] for v in rev.values()), tris=sum(v["tris"] for v in rev.values()),
             **AUTO["V2_" + nivel],
             por_objeto={k: dict(triangulos=v["triangulos"], vertices=v["vertices"], cuads=v["cuads"], tris=v["tris"],
                                 aristas_no_variedad=v["aristas_no_variedad"], aristas_abiertas=v["aristas_abiertas"],
                                 caras_area_cero=v["caras_area_cero"], volumen=v["volumen"]) for k, v in rev.items()})
    r["solape_ala_cuerpo"] = SOLAPE["V2_" + nivel]
    X = np.vstack([coords(o) for o in obs.values() if o.type == "MESH"])
    dx, dy, dz = (X.max(0) - X.min(0)).tolist()
    r["dimensiones_escena"] = dict(largo_x=round(dx, 4), envergadura_y=round(dy, 4), alto_z=round(dz, 4),
                                   ancho_entre_alto_perfil=round(dx / dz, 3), ancho_entre_alto_frente=round(dy / dz, 3),
                                   centro_caja=[round(float(v), 4) for v in (X.max(0) + X.min(0)) / 2])
    r["vertices_coincidentes"] = {k: dobles(o) for k, o in obs.items() if o.type == "MESH"}
    r["caras_de_esquina_partidas"] = ESQ["V2_" + nivel]
    print("MEDIDA vértices coincidentes", nivel, r["vertices_coincidentes"], "esquinas partidas", ESQ["V2_" + nivel])
    if RAPIDO:
        continue
    r["glb_importado_y_soldado"] = soldado("%s/glb/colibri_v2_%s.glb" % (OUT, nivel))
    if nivel == "heroe":
        try:
            oc = cristal(obs)
            rv = M1.revisar(oc["cristal"])
            r["cristal"] = dict(glb=exportar(oc, "colibri_v2_heroe_cristal", "V2_cristal"),
                                soldado_antes_de_exportar=SOLDAR_CRISTAL,
                                **{k: rv[k] for k in ("triangulos", "vertices", "cuads", "tris", "aristas_no_variedad",
                                                      "aristas_abiertas", "caras_area_cero", "volumen")})
            r["cristal"]["glb_importado_y_soldado"] = soldado(OUT + "/glb/colibri_v2_heroe_cristal.glb")
            if os.path.exists(OUT + "/glb/colibri_v2_heroe_cristal-r1.glb"):
                r["cristal"]["ronda_1_importado_y_soldado"] = soldado(OUT + "/glb/colibri_v2_heroe_cristal-r1.glb")
        except Exception as e:
            r["cristal"] = dict(error=repr(e)[:300])
    corto = lambda s_: {k: (v["aristas_abiertas"], v["aristas_no_variedad"]) for k, v in s_.items()}
    print("MEDIDA", nivel, r["triangulos"], "tri", g["bytes"], "bytes; abiertas/no variedad por pieza",
          {k: (v["aristas_abiertas"], v["aristas_no_variedad"], v["caras_area_cero"]) for k, v in r["por_objeto"].items()},
          "\n  roce", json.dumps(r["solape_ala_cuerpo"]), "\n  importado y soldado", corto(r["glb_importado_y_soldado"]),
          "\n  dimensiones", json.dumps(r["dimensiones_escena"]))
    if "cristal" in r:
        c_ = r["cristal"]
        print("MEDIDA cristal", {k: v for k, v in c_.items() if not isinstance(v, dict)},
              "\n  importado y soldado", corto(c_.get("glb_importado_y_soldado", {})),
              "\n  ronda 1", corto(c_.get("ronda_1_importado_y_soldado", {})))
    res["niveles"].append(r)
print("AVANCE glb heroe escrito en %.1f s" % (time.time() - t0))
if RAPIDO:
    sys.exit(0)

# ---------- 2. poses con los pesos de prueba: colisiones y estiramiento (nivel móvil) ----------
if not RAPIDO:
    base = REPOSO["movil"]
    rig = {k: caras_rigidas(base[k], "prueba_aleteo") for k in LADO}
    res["poses"]["control_reposo"] = dict(
        ala_entera_con_cuerpo=cruces(base["ala_izq"], base["cuerpo"]),
        ala_rigida_con_cuerpo=cruces(base["ala_izq"], base["cuerpo"], rig["ala_izq"]),
        ala_con_ala=cruces(base["ala_izq"], base["ala_der"]),
        caras_ala=len(base["ala_izq"].data.polygons), caras_ala_rigidas=len(rig["ala_izq"]))
    barrido = []
    for ang in range(-90, 91, 10):
        col, o = posar("tmp", base, dict(aleteo=ang), 1)
        barrido.append(dict(aleteo=ang, ala_rigida_con_cuerpo=cruces(o["ala_izq"], o["cuerpo"], rig["ala_izq"]),
                            ala_entera_con_cuerpo=cruces(o["ala_izq"], o["cuerpo"]),
                            ala_con_ala=cruces(o["ala_izq"], o["ala_der"]),
                            **estiramiento(base["ala_izq"], o["ala_izq"])))
        borrar(col)
    res["poses"]["aleteo"] = barrido
    # deformación en el héroe, como la midió el rig: aristas que cambian más de un 25 %.
    # lineal=1: un solo hueso por articulación con mezcla lineal (lo que hace una piel glTF); lineal=0: cada
    # punto gira su fracción del ángulo (lo que daría una cadena de varios huesos)
    hb, defo = REPOSO["heroe"], []
    for caso in [dict(aleteo=a, lineal=l) for l in (1, 0) for a in (80, 60, 40, -40)] \
            + [dict(cabeceo=s * 18, cabeza=s * 14, lineal=l) for l in (1, 0) for s in (1, -1)] \
            + [dict(cabeceo=s * 32, lineal=l) for l in (1, 0) for s in (1, -1)]:
        col, o = posar("tmp", hb, caso, 2)
        pieza = "ala_izq" if "aleteo" in caso else "cuerpo"
        defo.append(dict(pose=caso, pieza=pieza, **estiramiento(hb[pieza], o[pieza])))
        borrar(col)
    res["poses"]["deformacion_heroe"] = defo
    flex = []
    casos = [dict(curva=c) for c in (-40, -30, -20, -10, 10, 20, 30, 40)] + [dict(lado=c) for c in (-30, -15, 15, 30)] \
        + [dict(curva=30, lado=20), dict(curva=-30, lado=-20)] \
        + [dict(cabeceo=c) for c in (-25, 25)] + [dict(giro=c) for c in (-30, 30)] + [dict(cabeceo=20, giro=25)] \
        + [dict(aleteo=70, cabeceo=25, curva=40), dict(aleteo=-50, giro=30, curva=-40)]
    for caso in casos:
        col, o = posar("tmp", base, caso, 1)
        flex.append(dict(pose=caso, autocruces_cuerpo=autocruces(o["cuerpo"]),
                         cuerpo_con_ala_rigida=cruces(o["ala_izq"], o["cuerpo"], rig["ala_izq"])
                         + cruces(o["ala_der"], o["cuerpo"], rig["ala_der"]),
                         volumen_positivo=M1.revisar(o["cuerpo"])["volumen"] > 0,
                         **estiramiento(base["cuerpo"], o["cuerpo"])))
        borrar(col)
    res["poses"]["flexion"] = flex
    print("MEDIDA control", json.dumps(res["poses"]["control_reposo"]))
    print("MEDIDA aleteo (ángulo, ala entera-cuerpo, ala-ala, aristas fuera de 25 %):",
          [(b["aleteo"], b["ala_entera_con_cuerpo"], b["ala_con_ala"], b["aristas_fuera_25"]) for b in barrido])
    for d_ in defo:
        print("MEDIDA deformación", d_["pose"], d_["aristas_fuera_25"], "de", d_["aristas"], d_["arista_min"], d_["arista_max"])
    for d_ in flex:
        print("MEDIDA flexión", d_["pose"], "autocruces", d_["autocruces_cuerpo"], "fuera", d_["aristas_fuera_25"],
              d_["arista_min"], d_["arista_max"])
    for nom, pose in (("aleteo_arriba", dict(aleteo=-70)), ("aleteo_medio", dict(aleteo=35)), ("aleteo_abajo", dict(aleteo=70)),
                      ("flex_enrosca", dict(curva=40, lado=20)), ("flex_abre", dict(curva=-40, lado=-20)),
                      ("flex_cuello", dict(cabeceo=18, cabeza=14, giro=25, lado=30))):
        posar("V2_pose_" + nom, REPOSO["heroe"], pose, 2, normales_union=True)
    col = coleccion("V2_jaula")
    objeto("jaula_cuerpo", JC, V.a3(XA["cuerpo"]), col)
    for nom, lado in LADO.items():
        objeto("jaula_" + nom, JA[lado], V.a3(XA[nom]), col)

res["segundos"] = round(time.time() - t0, 1)
with open(OUT + ("/medidas_rapido.json" if RAPIDO else "/medidas.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT + "/colibri_v2.blend")
print("LISTO construir V2 en %.1f s" % (time.time() - t0))
