# ES-0033 — utilidades de escultura de concepto por script (Blender 5.1, sin interfaz).
# Boceto para ser fotografiado: sin UV, sin presupuesto de triángulos, sin rig.
# Ejes: +X hacia el pico, +Y izquierda del ave, +Z arriba. Unidad ~ largo de cabeza+tronco x 2.
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

PI = math.pi


def rad(g):
    return g * PI / 180.0


# ---------------------------------------------------------------- escena
def limpiar():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for bloque in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
                   bpy.data.lights, bpy.data.actions, bpy.data.images):
        for b in list(bloque):
            if b.users == 0:
                bloque.remove(b)


def col():
    return bpy.context.scene.collection


def nuevo_obj(nombre, malla, mat=None, padre=None, M=None):
    ob = bpy.data.objects.new(nombre, malla)
    col().objects.link(ob)
    if padre is not None:
        ob.parent = padre
    if M is not None:
        ob.matrix_basis = M
    if mat is not None:
        if len(malla.materials) == 0:
            malla.materials.append(None)
        ob.material_slots[0].link = 'OBJECT'
        ob.material_slots[0].material = mat
    return ob


def vacio(nombre, M=None, padre=None):
    ob = bpy.data.objects.new(nombre, None)
    col().objects.link(ob)
    if padre is not None:
        ob.parent = padre
    if M is not None:
        ob.matrix_basis = M
    return ob


def suave(malla):
    n = len(malla.polygons)
    malla.polygons.foreach_set('use_smooth', [True] * n)
    malla.update()


def malla_de(nombre, verts, caras, recalc=True):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(map(float, v)) for v in verts], [], caras)
    me.update()
    if recalc:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    suave(me)
    return me


# ---------------------------------------------------------------- espina
def catmull(ctrl, n):
    P = np.array(ctrl, dtype=float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    m = len(ctrl) - 1
    out = []
    for k in range(n):
        s = k / (n - 1) * m
        i = min(int(s), m - 1)
        u = s - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return np.array(out)


class Espina:
    """Curva con radios (lateral, dorsal, ventral) y marco de transporte paralelo.
    S = lateral, U = S x T (dorsal si la espina va de cabeza a cola con S=+Y)."""

    def __init__(self, ctrl, n=80, ref=(0, 1, 0)):
        A = catmull(ctrl, n)
        self.P = A[:, :3]
        self.R = np.maximum(A[:, 3:6], 5e-4)
        self.n = n
        T = np.gradient(self.P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        self.T = T
        S = np.zeros_like(T)
        U = np.zeros_like(T)
        s = np.array(ref, float)
        for i in range(n):
            s = s - T[i] * s.dot(T[i])
            s /= np.linalg.norm(s)
            S[i] = s
            U[i] = np.cross(s, T[i])
        self.S, self.U = S, U
        self.largo = float(np.sum(np.linalg.norm(np.diff(self.P, axis=0), axis=1)))

    def en(self, t):
        x = min(max(t, 0.0), 1.0) * (self.n - 1)
        i = min(int(x), self.n - 2)
        u = x - i
        f = lambda A: A[i] * (1 - u) + A[i + 1] * u
        T = f(self.T); T = T / np.linalg.norm(T)
        S = f(self.S); S = S - T * S.dot(T); S = S / np.linalg.norm(S)
        return f(self.P), T, S, np.cross(S, T), f(self.R)

    def punto(self, t, th, k=1.0):
        P, T, S, U, R = self.en(t)
        s_ = math.sin(th)
        rz = R[1] if s_ >= 0 else R[2]
        return P + k * (S * R[0] * math.cos(th) + U * rz * s_)


def tubo_malla(nombre, esp, seg=20):
    verts, caras = [], []
    n = esp.n
    for i in range(n):
        ry, ru, rd = esp.R[i]
        for j in range(seg):
            a = 2 * PI * j / seg
            c, s_ = math.cos(a), math.sin(a)
            rz = ru if s_ >= 0 else rd
            verts.append(esp.P[i] + esp.S[i] * ry * c + esp.U[i] * rz * s_)
    for i in range(n - 1):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            caras.append((a, b, b + seg, a + seg))
    verts.append(esp.P[0]); verts.append(esp.P[-1])
    c0, c1 = n * seg, n * seg + 1
    for j in range(seg):
        caras.append((c0, (j + 1) % seg, j))
        caras.append((c1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg))
    return malla_de(nombre, verts, caras)


def tubo(nombre, ctrl, n=60, seg=20, ref=(0, 1, 0), mat=None, padre=None):
    esp = Espina(ctrl, n=n, ref=ref)
    return nuevo_obj(nombre, tubo_malla(nombre, esp, seg), mat, padre), esp


def elipsoide(nombre, centro, ex, ey, ez, mat=None, seg=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
    M = Matrix(((ex[0], ey[0], ez[0], centro[0]), (ex[1], ey[1], ez[1], centro[1]),
                (ex[2], ey[2], ez[2], centro[2]), (0, 0, 0, 1)))
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me); bm.free()
    suave(me)
    return nuevo_obj(nombre, me, mat)


def esfera(nombre, centro, r, mat=None, seg=24):
    return elipsoide(nombre, centro, (r, 0, 0), (0, r, 0), (0, 0, r), mat, seg)


def fundir(nombre, objs, voxel=0.005, pasadas=6, mat=None):
    """Une sólidos cerrados en una sola piel (remallado por vóxeles + suavizado)."""
    bm = bmesh.new()
    for o in objs:
        tmp = o.data.copy()
        tmp.transform(o.matrix_world)
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        bpy.data.objects.remove(o, do_unlink=True)
    me = bpy.data.meshes.new(nombre + '_src')
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(nombre, me)
    col().objects.link(ob)
    m = ob.modifiers.new('rm', 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = voxel
    m.adaptivity = 0.0
    if pasadas:
        s = ob.modifiers.new('sm', 'SMOOTH')
        s.factor = 0.5
        s.iterations = pasadas
    deps = bpy.context.evaluated_depsgraph_get()
    me2 = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    ob.modifiers.clear()
    ob.data = me2
    bpy.data.meshes.remove(me)
    me2.name = nombre
    suave(me2)
    if mat is not None:
        me2.materials.clear()
        me2.materials.append(mat)
    return ob


def bvh_de(ob):
    me = ob.data
    vs = [ob.matrix_world @ v.co for v in me.vertices]
    ps = [tuple(p.vertices) for p in me.polygons]
    return BVHTree.FromPolygons(vs, ps)


# ---------------------------------------------------------------- plumas
def malla_pluma(nombre, W=0.3, e=1.0, k=3.0, comba=0.25, arco=0.0, grosor=0.03,
                asim=0.0, sable=0.0, raquis=0.02, nu=10, nv=3):
    """Pluma unidad (largo 1 sobre +X, cara externa +Z) con grosor, comba, arco y raquis."""
    cols = 2 * nv + 1
    top, bot = [], []
    for i in range(nu + 1):
        u = i / nu
        w = W * max(0.0, 1 - abs(2 * u ** e - 1) ** k) ** 0.5
        for j in range(cols):
            v = j / nv - 1
            wf = w * ((1 - asim) if v < 0 else (1 + asim))
            x = u
            y = v * wf + sable * u * u
            z = arco * u * u - comba * w * v * v
            g = grosor * math.sqrt(max(0, 1 - v * v)) * math.sqrt(min(1, u * 5)) * math.sqrt(max(0, 1 - u ** 4))
            r = raquis * math.exp(-(v / 0.2) ** 2) * (1 - u) * min(1, u * 8)
            top.append((x, y, z + g * 0.5 + r))
            bot.append((x, y, z - g * 0.5))
    verts = list(top)
    mapa = {}
    for i in range(nu + 1):
        for j in range(cols):
            idx = i * cols + j
            if i in (0, nu) or j in (0, cols - 1):
                mapa[idx] = idx
            else:
                mapa[idx] = len(verts)
                verts.append(bot[idx])
    caras = []
    for i in range(nu):
        for j in range(cols - 1):
            a, b, c, d = i * cols + j, (i + 1) * cols + j, (i + 1) * cols + j + 1, i * cols + j + 1
            caras.append((a, b, c, d))
            caras.append((mapa[a], mapa[d], mapa[c], mapa[b]))
    me = malla_de(nombre, verts, caras, recalc=False)
    me.materials.append(None)
    return me


def marco(x, y, z, o, s=1.0, sy=None):
    sy = s if sy is None else sy
    return Matrix(((x[0] * s, y[0] * sy, z[0] * s, o[0]), (x[1] * s, y[1] * sy, z[1] * s, o[1]),
                   (x[2] * s, y[2] * sy, z[2] * s, o[2]), (0, 0, 0, 1)))


def plantar(esp, bvh, t, th, malla, largo, alzar, mat, ancho=1.0, giro=0.0, omit=None, padre=None):
    P, T, S, U, R = esp.en(t)
    d = S * math.cos(th) + U * math.sin(th)
    loc, nor, idx, dist = bvh.ray_cast(Vector(P), Vector(d), 2.0)
    if loc is None:
        return None
    n = np.array(nor)
    if n.dot(d) < 0:
        n = -n
    f = T - n * T.dot(n)
    nf = np.linalg.norm(f)
    if nf < 1e-6:
        return None
    f /= nf
    loc = np.array(loc)
    if omit is not None and omit(loc, f):
        return None
    ca, sa = math.cos(alzar), math.sin(alzar)
    x = f * ca + n * sa
    z = n * ca - f * sa
    y = np.cross(z, x)
    if giro:
        cg, sg = math.cos(giro), math.sin(giro)
        y, z = y * cg + z * sg, z * cg - y * sg
    base = loc - n * largo * 0.03
    return nuevo_obj('pl', malla, mat, padre, marco(x, y, z, base, largo, largo * ancho))


def cubrir(esp, bvh, t0, t1, th0, th1, f_largo, f_tipo, rng, paso=0.4, dens=0.75,
           f_alzar=None, jit=0.18, omit=None, padre=None, wrel=0.3):
    """Filas imbricadas. f_tipo(t, th) -> (malla, material, factor, ancho) o None."""
    t = t0
    fila = 0
    cuenta = 0
    while t < t1:
        P, T, S, U, R = esp.en(t)
        l = f_largo(t)
        r = (R[0] + 0.5 * (R[1] + R[2])) / 2
        n = max(3, int((th1 - th0) * r / (l * 2 * wrel * dens)))
        dt = l * paso / esp.largo
        for j in range(n):
            th = th0 + (th1 - th0) * ((j + 0.5 * (fila % 2) + rng.uniform(-jit, jit)) / n)
            tipo = f_tipo(t, th % (2 * PI))
            if tipo is None:
                continue
            malla, mat, k, ancho = tipo
            alz = f_alzar(t, th % (2 * PI)) if f_alzar else 0.2
            o = plantar(esp, bvh, t + rng.uniform(-jit, jit) * dt, th, malla, l * k * rng.uniform(0.9, 1.1),
                        alz + rng.uniform(-0.08, 0.10), mat, ancho, rng.uniform(-0.22, 0.22), omit, padre)
            if o is not None:
                cuenta += 1
        t += dt
        fila += 1
    return cuenta


def malla_ventosa(nombre='ventosa', seg=14):
    perfil = [(0.0, 0.04), (0.3, 0.06), (0.55, 0.17), (0.8, 0.31), (1.0, 0.29), (1.12, 0.15),
              (1.1, 0.0), (0.9, -0.12), (0.0, -0.12)]
    verts, caras = [], []
    for (r, z) in perfil:
        for j in range(seg):
            a = 2 * PI * j / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(perfil) - 1):
        for j in range(seg):
            a = i * seg + j
            b = i * seg + (j + 1) % seg
            caras.append((a, b, b + seg, a + seg))
    me = malla_de(nombre, verts, caras)
    me.materials.append(None)
    return me


def tortuga(p0, phi0, L, curv, n=40, lat=0.0):
    """Camino en el plano XZ: rumbo inicial phi0 (grados), curvatura en grados por tramo
    (lista interpolada; positiva = se enrosca hacia delante/ventral). lat: deriva en Y."""
    pts = []
    phi = rad(phi0)
    p = np.array(p0, float)
    ks = np.linspace(0, 1, len(curv))
    for i in range(n + 1):
        s = i / n
        pts.append((p[0], p[1] + lat * L * s * s, p[2]))
        phi += rad(float(np.interp(s, ks, curv))) / n
        p = p + (L / n) * np.array([math.cos(phi), 0, math.sin(phi)])
    return pts


# ---------------------------------------------------------------- materiales
def _mat(nombre):
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = next((x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED'), None)
    out = next((x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'), None)
    if out is None:
        out = nt.nodes.new('ShaderNodeOutputMaterial')
    if b is None:
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        nt.links.new(b.outputs[0], out.inputs[0])
    return m, nt, b, out


def _pon(b, **kw):
    for k, v in kw.items():
        if k in b.inputs:
            ent = b.inputs[k]
            if isinstance(v, tuple) and len(v) == 3 and ent.type == 'RGBA':
                v = (*v, 1.0)
            ent.default_value = v
        else:
            print('AVISO: entrada inexistente', k)


def _ent(n, ident):
    return next(s for s in n.inputs if s.identifier == ident)


def _sal(n, ident):
    return next(s for s in n.outputs if s.identifier == ident)


def mat_simple(nombre, color, rough=0.5, metal=0.0, **kw):
    m, nt, b, out = _mat(nombre)
    _pon(b, **{'Base Color': color, 'Roughness': rough, 'Metallic': metal})
    _pon(b, **kw)
    return m


def mat_emision(nombre, color, fuerza=1.0):
    m, nt, b, out = _mat(nombre)
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = fuerza
    nt.links.new(e.outputs[0], out.inputs[0])
    return m


def mat_pluma(nombre, c1, c2, rough=0.25, metal=0.85, var=0.5, barbas=60.0, relieve=0.25, coat=0.0):
    """Base oscura; color solo como reflejo (metal de lóbulo estrecho). c1 de frente, c2 rasante.
    Tono y valor rotos pluma a pluma (Object Info > Random). Sin emisión."""
    m, nt, b, out = _mat(nombre)
    N = nt.nodes.new
    L = nt.links.new
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = 0.35
    mix = N('ShaderNodeMix'); mix.data_type = 'RGBA'
    _ent(mix, 'A_Color').default_value = (*c1, 1)
    _ent(mix, 'B_Color').default_value = (*c2, 1)
    L(lw.outputs['Facing'], _ent(mix, 'Factor_Float'))
    oi = N('ShaderNodeObjectInfo')
    hsv = N('ShaderNodeHueSaturation')
    mh = N('ShaderNodeMapRange'); mh.inputs[3].default_value = 0.5 - 0.05 * var; mh.inputs[4].default_value = 0.5 + 0.05 * var
    mv = N('ShaderNodeMapRange'); mv.inputs[3].default_value = 1 - 0.55 * var; mv.inputs[4].default_value = 1 + 0.45 * var
    L(oi.outputs['Random'], mh.inputs[0]); L(oi.outputs['Random'], mv.inputs[0])
    L(mh.outputs[0], hsv.inputs['Hue']); L(mv.outputs[0], hsv.inputs['Value'])
    L(_sal(mix, 'Result_Color'), hsv.inputs['Color'])
    L(hsv.outputs[0], b.inputs['Base Color'])
    _pon(b, **{'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': 0.15})
    # barbas en espiga: relieve procedural sobre la pieza real
    tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ')
    L(tc.outputs['Object'], sx.inputs[0])
    ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(sx.outputs['Y'], ab.inputs[0])
    ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 1.6
    L(ab.outputs[0], ma.inputs[0]); L(sx.outputs['X'], ma.inputs[2])
    cx = N('ShaderNodeCombineXYZ'); L(ma.outputs[0], cx.inputs['X'])
    wv = N('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = barbas
    L(cx.outputs[0], wv.inputs['Vector'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = relieve
    L(wv.outputs['Fac'], bp.inputs['Height'])
    L(bp.outputs[0], b.inputs['Normal'])
    return m


def mat_piel(nombre, color, rough=0.45, sss=0.3, radio=(0.02, 0.03, 0.05), grano=220.0, relieve=0.3, coat=0.2):
    m, nt, b, out = _mat(nombre)
    N = nt.nodes.new
    L = nt.links.new
    _pon(b, **{'Base Color': color, 'Roughness': rough, 'Subsurface Weight': sss,
               'Subsurface Radius': radio, 'Subsurface Scale': 1.0, 'Coat Weight': coat, 'Coat Roughness': 0.25})
    tc = N('ShaderNodeTexCoord')
    vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = grano
    L(tc.outputs['Object'], vo.inputs['Vector'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = relieve
    L(vo.outputs['Distance'], bp.inputs['Height'])
    L(bp.outputs[0], b.inputs['Normal'])
    return m


def mat_gel(nombre, tinte=(0.62, 0.8, 1.0), rough=0.28, ior=1.35, vol=(0.25, 0.5, 1.0), dens=18.0, aniso=0.5, coat=0.3):
    """Gel / vidrio lechoso: transmisión esmerilada + volumen que dispersa. Sin emisión."""
    m, nt, b, out = _mat(nombre)
    _pon(b, **{'Base Color': tinte, 'Roughness': rough, 'IOR': ior, 'Transmission Weight': 1.0,
               'Coat Weight': coat, 'Coat Roughness': 0.08})
    if dens > 0:
        v = nt.nodes.new('ShaderNodeVolumePrincipled')
        v.inputs['Color'].default_value = (*vol, 1)
        v.inputs['Density'].default_value = dens
        v.inputs['Anisotropy'].default_value = aniso
        nt.links.new(v.outputs[0], out.inputs['Volume'])
    return m


# ---------------------------------------------------------------- render
def preparar(res=(640, 480), muestras=32, fondo=(0.003, 0.004, 0.007), denoise=True, blur=0.0):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = muestras
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = denoise
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception as ex:
        print('AVISO denoiser', ex)
    sc.cycles.max_bounces = 8
    sc.cycles.transmission_bounces = 8
    sc.cycles.volume_bounces = 2
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.sample_clamp_indirect = 4.0
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.compression = 100
    sc.render.use_motion_blur = blur > 0
    if blur > 0:
        sc.render.motion_blur_shutter = blur
    sc.frame_set(1)
    w = sc.world or bpy.data.worlds.new('mundo')
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
    bg.inputs[0].default_value = (*fondo, 1)
    bg.inputs[1].default_value = 1.0
    return sc


def camara(centro, az=0.0, el=0.0, dist=3.0, lente=70.0, orto=None, fstop=None, foco=None):
    """az=0: lateral desde -Y (el ave mira a la derecha). az>0 gira hacia el frente."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam')
    ob = bpy.data.objects.new('cam', cd)
    col().objects.link(ob)
    a, e = rad(az), rad(el)
    c = Vector(centro)
    pos = c + dist * Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    ob.location = pos
    ob.rotation_euler = (c - pos).to_track_quat('-Z', 'Y').to_euler()
    if orto:
        cd.type = 'ORTHO'
        cd.ortho_scale = orto
    else:
        cd.lens = lente
    cd.clip_start = 0.01
    cd.clip_end = 100
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = foco if foco else dist
    sc.camera = ob
    return ob


def luz(pos, hacia, potencia, tam=0.6, color=(1, 1, 1), nombre='luz', spread=None):
    ld = bpy.data.lights.new(nombre, 'AREA')
    ld.energy = potencia
    ld.size = tam
    ld.color = color
    if spread is not None:
        ld.spread = spread
    ob = bpy.data.objects.new(nombre, ld)
    col().objects.link(ob)
    ob.location = pos
    ob.rotation_euler = (Vector(hacia) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def render(ruta):
    sc = bpy.context.scene
    sc.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    print('RENDER', ruta, os.path.getsize(ruta), 'bytes')


def montar(rutas, cols_, salida, margen=3):
    arr = []
    for r in rutas:
        im = bpy.data.images.load(r)
        w, h = im.size
        a = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(a)
        arr.append(a.reshape(h, w, 4))
        bpy.data.images.remove(im)
    h, w = arr[0].shape[:2]
    filas = (len(arr) + cols_ - 1) // cols_
    W = cols_ * w + (cols_ + 1) * margen
    H = filas * h + (filas + 1) * margen
    lienzo = np.zeros((H, W, 4), np.float32)
    lienzo[..., 3] = 1
    lienzo[..., :3] = 0.25
    for k, a in enumerate(arr):
        f, c = divmod(k, cols_)
        y0 = H - (f + 1) * (h + margen)
        x0 = margen + c * (w + margen)
        lienzo[y0:y0 + h, x0:x0 + w, :] = a
    out = bpy.data.images.new('montaje', W, H, alpha=False)
    out.pixels.foreach_set(lienzo.ravel())
    out.filepath_raw = salida
    out.file_format = 'PNG'
    out.save()
    bpy.data.images.remove(out)
    print('MONTAJE', salida, W, H, os.path.getsize(salida), 'bytes')
