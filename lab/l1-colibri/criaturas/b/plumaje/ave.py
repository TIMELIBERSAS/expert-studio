# ES-0033 — entregables 3 (distribución y geometría del plumaje) y 5 (estudio de movimiento).
# Colibrí natural completo: cuerpo, alas y cola. NINGUNA pluma se coloca a mano:
#   - cuerpo: Geometry Nodes reparte puntos sobre la piel según campos por vértice (densidad por tracto,
#     flujo, talla, tipo, color de zona) e instancia el molde que toca;
#   - alas y cola: una nube de puntos guía generada por fórmula (10 primarias, 6 secundarias, coberteras
#     por filas, 10 rectrices) con los mismos campos, y el mismo árbol de nodos la convierte en plumas.
# El ala es una pala rígida: toda la pose es una rotación en el hombro.
# Uso: blender -b ... -P ave.py -- pose=despegue modo=hero|zonas|tallas lod=alta|baja res=318x240
#        "vistas=az,el,lente:dist,cx,cy,cz;..." out=... blur=0 medir=0
import sys, os, time, json, math
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.dirname(AQUI))
import bpy
import numpy as np
from mathutils import Matrix, Vector
from criatura_lib import *
import criatura_lib as cl
from concepto3 import M_ala, deformar
import plumaje as pl

B = dict(pose='despegue', modo='hero', lod='alta', res='318x240', spp='32', blur='0', medir='0',
         vistas='30,8,85:5.2,0,0,-0.05', out=AQUI + '/salida/ave', dens='1.5')
for a in sys.argv[sys.argv.index('--') + 1:]:
    k, v = a.split('=', 1)
    B[k] = v

Yv = np.array([0, 1.0, 0])
TIPOS = ('escama', 'contorno', 'cobertera', 'remera', 'secundaria', 'rectriz')
ZONA = dict(corona=(0.015, 0.09, 0.62), mejilla=(0.02, 0.32, 0.78), gorguera=(0.02, 0.26, 0.80),
            dorso=(0.012, 0.06, 0.40), pecho=(0.02, 0.10, 0.50), vientre=(0.02, 0.04, 0.16),
            cobertera=(0.012, 0.05, 0.34), vuelo=(0.012, 0.03, 0.20), cola=(0.014, 0.035, 0.26))
FALSO = dict(corona=(0.9, 0.1, 0.5), mejilla=(0.1, 0.9, 0.9), gorguera=(0.1, 0.5, 1.0), dorso=(0.15, 0.2, 0.8),
             pecho=(1.0, 0.8, 0.1), vientre=(0.6, 0.6, 0.6), cobertera=(0.2, 0.8, 0.3), vuelo=(1.0, 0.45, 0.1),
             cola=(0.75, 0.2, 0.9))


def color_talla(l):
    """Rampa de talla (escala logarítmica, 7 mm..330 mm en unidades del modelo x1000)."""
    f = (math.log(l) - math.log(0.006)) / (math.log(0.36) - math.log(0.006))
    f = min(max(f, 0), 1)
    stops = [(0.05, 0.1, 0.9), (0.1, 0.85, 0.85), (0.95, 0.9, 0.1), (0.95, 0.15, 0.1)]
    x = f * 3
    i = min(int(x), 2)
    u = x - i
    return tuple(stops[i][k] * (1 - u) + stops[i + 1][k] * u for k in range(3))


def color_de(zona, l):
    if B['modo'] == 'zonas':
        return FALSO[zona]
    if B['modo'] == 'tallas':
        return color_talla(l)
    return ZONA[zona]


# ------------------------------------------------------------------ cuerpo
class Cuerpo:
    def __init__(self, inc):
        g = rad(inc)
        self.a = np.array([math.cos(g), 0, math.sin(g)])
        self.d = np.array([-math.sin(g), 0, math.cos(g)])
        nb = self.tor(0.115)
        ac = rad(45 + (inc - 45) * 0.45) * 0.9          # el cuello compensa: la cabeza queda nivelada
        self.H = nb + 0.085 * np.array([math.cos(ac), 0, math.sin(ac)])
        hx, hz = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
        self.hx, self.hz = hx, hz
        H = self.H
        self.B0 = H + 0.058 * hx - 0.006 * hz
        self.ojos = [H + 0.027 * hx + 0.008 * hz + Yv * s * 0.0445 for s in (1, -1)]
        self.ctrl = [
            (*(H + 0.066 * hx - 0.004 * hz), .014, .014, .014),
            (*(H + 0.040 * hx), .045, .046, .042),
            (*H, .062, .064, .058),
            (*((H + nb) / 2), .053, .052, .054),
            (*nb, .064, .058, .072),
            (*self.tor(0.06, 0.004), .084, .074, .100),
            (*self.tor(0.0), .092, .078, .120),
            (*self.tor(-0.08), .078, .070, .090),
            (*self.tor(-0.155), .052, .050, .054),
            (*self.tor(-0.21), .036, .036, .034),
            (*self.tor(-0.255), .020, .022, .018),
        ]
        self.hombro = self.tor(0.070, 0.050) + Yv * 0.064
        self.raiz_cola = self.tor(-0.235, 0.006)

    def tor(self, s, dz=0.0):
        return self.a * s + self.d * dz


def zona_cuerpo(t, th):
    dorsal = math.sin(th)
    if t < 0.30:
        if dorsal > 0.25:
            return 'corona'
        if dorsal > -0.25:
            return 'mejilla' if t > 0.08 else 'corona'
        return 'gorguera'
    if t < 0.44 and dorsal < -0.3:
        return 'gorguera'
    if t < 0.66 and dorsal < -0.3:
        return 'pecho'
    if dorsal < -0.4:
        return 'vientre'
    return 'dorso'


def talla_cuerpo(t, th):
    """Escamas pequeñas en cabeza, garganta y pecho; crecen de forma gradual hacia dorso y rabadilla."""
    l = float(np.interp(t, [0.0, 0.12, 0.3, 0.45, 0.7, 0.9, 1.0], [0.006, 0.010, 0.014, 0.020, 0.030, 0.040, 0.046]))
    if math.sin(th) < -0.3 and 0.3 < t < 0.66:
        l *= 0.8                                  # pecho: algo más menudas que el dorso a la misma altura
    return l


def malla_cuerpo(C, n=72, seg=32):
    esp = Espina(C.ctrl, n=n)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(esp.P, axis=0), axis=1))])
    arc /= arc[-1]
    kd = float(B['dens'])
    verts, uv, flujo, tall, fac, col, tipo = [], [], [], [], [], [], []
    for i in range(n):
        t = i / (n - 1)
        ry, ru, rdn = esp.R[i]
        for j in range(seg + 1):
            th = 2 * PI * (j % seg) / seg
            c, s_ = math.cos(th), math.sin(th)
            p = esp.P[i] + esp.S[i] * ry * c + esp.U[i] * (ru if s_ >= 0 else rdn) * s_
            verts.append(p); uv.append((j / seg, arc[i]))
            f = esp.T[i] - 0.28 * abs(c) * esp.U[i]
            flujo.append(f / np.linalg.norm(f))
            l = talla_cuerpo(t, th)
            z = zona_cuerpo(t, th)
            tr = 1.0
            if abs(th - 1.5 * PI) < rad(7) and t > 0.34:
                tr = 0.55                      # apterio ventral medio (ralo, lo tapan las vecinas)
            if 0.45 < t < 0.8 and rad(18) < abs(th - 1.5 * PI) - rad(50) < rad(32):
                tr = 0.6                       # apterio del flanco, bajo el ala
            if t > 0.975 or (p - C.B0).dot(C.hx) > 0.016:
                tr = 0.0
            for o in C.ojos:
                if np.linalg.norm(p - o) < 0.0155:
                    tr = 0.0
            tall.append(l); fac.append(min(1.0, kd * tr * 6.45 / (l * l) / pl.DMAX))
            col.append((*color_de(z, l), 1.0))
            tipo.append(0.0 if (t < 0.44 or z in ('pecho',)) else 1.0)
    caras = []
    for i in range(n - 1):
        for j in range(seg):
            q = i * (seg + 1) + j
            caras.append((q, q + 1, q + seg + 2, q + seg + 1))
    me = malla_de('cuerpo', verts, caras)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([uv[l.vertex_index] for l in me.loops], np.float32).ravel())
    _campos(me, flujo, None, tall, col, tipo, fac)
    ob = nuevo_obj('cuerpo', me)
    me.materials.append(mat_simple('piel', (0.008, 0.012, 0.03), rough=0.5))
    return ob


def _campos(me, flujo, nrm, tall, col, tipo, fac=None):
    f32 = np.float32
    me.attributes.new('flujo', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(flujo, f32).ravel())
    if nrm is not None:
        me.attributes.new('nrm', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(nrm, f32).ravel())
    me.attributes.new('talla', 'FLOAT', 'POINT').data.foreach_set('value', np.array(tall, f32))
    me.attributes.new('tipo', 'FLOAT', 'POINT').data.foreach_set('value', np.array(tipo, f32))
    me.attributes.new('zona', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array(col, f32).ravel())
    if fac is not None:
        me.attributes.new('factor', 'FLOAT', 'POINT').data.foreach_set('value', np.array(fac, f32))


# ------------------------------------------------------------------ guías de ala y cola (por fórmula)
def guia(nombre, reg):
    """reg: lista de (matriz 4x4 de la pluma, tipo, zona). La matriz lleva base, dirección, normal y largo."""
    P, F, Nn, Tl, Co, Ti = [], [], [], [], [], []
    for M, tipo, zona in reg:
        x = M.col[0].xyz
        l = x.length
        P.append(tuple(M.translation)); F.append(tuple(x / l)); Nn.append(tuple(M.col[2].xyz.normalized()))
        Tl.append(l); Co.append((*color_de(zona, l), 1.0)); Ti.append(float(TIPOS.index(tipo)))
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(P, [], [])
    _campos(me, F, Nn, Tl, Co, Ti)
    return me


def reg_ala(Lw=0.62, tors=-16.0, flex=0.26):
    k = Lw / 0.46
    S0 = np.array([0.0, 0.0]); E = np.array([-0.018, 0.022]) * k
    Wr = np.array([0.008, 0.052]) * k; Mt = np.array([0.002, 0.135]) * k
    reg = []

    def pon(tipo, zona, base, delta, largo, z=0.0, rodar=0.0, alzar=0.0, cara=1):
        g = rad(delta)
        x = np.array([-math.sin(g), math.cos(g), 0.0])
        zz = np.array([0, 0, 1.0])
        M = cl.marco(x, np.cross(zz, x), zz, (base[0], base[1], z), largo)
        M = M @ Matrix.Rotation(rad(rodar), 4, 'X') @ Matrix.Rotation(-rad(alzar), 4, 'Y')
        if cara < 0:
            M = M @ Matrix.Rotation(PI, 4, 'X')
        reg.append((deformar(M, tors, flex, Lw), tipo, zona))

    for i in range(10):                       # primarias p1..p10 sobre la mano: casi toda la pala
        f = i / 9
        base = Wr + (Mt - Wr) * (f * 0.96) + np.array([-0.004, 0])
        delta = 46 + (3 - 46) * f ** 0.75
        largo = (0.19 + (0.36 - 0.19) * f ** 0.9) * k
        pon('remera', 'vuelo', base, delta, largo, z=-0.0016 * i, rodar=-7)
        pon('cobertera', 'cobertera', base + np.array([0.004, 0]), delta + 3, largo * 0.34, z=0.0045 - 0.001 * i, alzar=2)
        pon('cobertera', 'vientre', base, delta + 2, largo * 0.28, z=-0.006 - 0.0016 * i, cara=-1)
    for j in range(6):                        # secundarias s1..s6 sobre el antebrazo
        f = (j + 1) / 6.5
        base = Wr + (E - Wr) * f + np.array([-0.004, 0])
        delta = 50 + 24 * f
        largo = (0.175 - 0.035 * f) * k
        pon('secundaria', 'vuelo', base, delta, largo, z=0.0016 * (j + 1), rodar=-5)
        pon('cobertera', 'cobertera', base + np.array([0.004, 0]), delta, largo * 0.42, z=0.006 + 0.001 * j, alzar=2)
        pon('cobertera', 'vientre', base, delta, largo * 0.34, z=-0.005, cara=-1)
    rng = np.random.default_rng(4)            # coberteras medianas y menores: filas de escamas sobre el brazo
    for fila, (lar, dz, off) in enumerate(((0.050, 0.0085, -0.006), (0.036, 0.0105, 0.002), (0.026, 0.012, 0.009),
                                           (0.018, 0.013, 0.014))):
        n = 13 + 4 * fila
        for i in range(n):
            f = (i + 0.5 * (fila % 2)) / n
            q = S0 + (Wr - S0) * (f / 0.3) if f < 0.3 else Wr + (Mt - Wr) * ((f - 0.3) / 0.7)
            delta = 78 - 62 * f ** 0.8 + rng.uniform(-5, 5)
            esc = (1.0 - 0.45 * f) * k
            o = np.array([off * (1 - 0.5 * f), 0])
            pon('escama', 'cobertera', q + o, delta, lar * esc, z=dz * (1 - 0.5 * f), alzar=5)
            pon('escama', 'vientre', q + o, delta, lar * esc, z=-dz * (1 - 0.5 * f), alzar=5, cara=-1)
    return reg


def reg_cola(abre=30.0, largo=0.30):
    """10 rectrices (5 por lado) en abanico; local: +X hacia atrás, +Z dorsal. abre = semiángulo en grados."""
    reg = []
    for i in range(10):
        f = (i + 0.5) / 10 * 2 - 1                 # -1..1 de un borde al otro
        g = rad(abre * f)
        x = np.array([math.cos(g), math.sin(g), 0.0])
        zz = np.array([0, 0, 1.0])
        l = largo * (0.86 + 0.14 * abs(f))
        base = (0.0, 0.016 * f, 0.004 - 0.0035 * abs(f) * 5)
        M = cl.marco(x, np.cross(zz, x), zz, base, l) @ Matrix.Rotation(rad(8 * f), 4, 'X')
        reg.append((M, 'rectriz', 'cola'))
        for cara, zona in ((1, 'dorso'), (-1, 'vientre')):          # supra e infracaudales
            Mc = cl.marco(x, np.cross(zz, x), zz, (base[0] - 0.01, base[1], base[2] + 0.004 * cara), l * 0.33)
            if cara < 0:
                Mc = Mc @ Matrix.Rotation(PI, 4, 'X')
            reg.append((Mc, 'cobertera', zona))
    return reg


# ------------------------------------------------------------------ moldes y materiales
def moldes(lod):
    alta = lod == 'alta'
    q = lambda a_, b_: a_ if alta else b_
    defs = dict(
        escama=dict(W=0.40, e=1.5, k=2.2, comba=0.35, arco=-0.10, grosor=0.04, raquis=0.02, nu=q(8, 3), nv=q(3, 1)),
        contorno=dict(W=0.30, e=1.25, k=2.5, comba=0.30, arco=-0.14, grosor=0.04, raquis=0.02, nu=q(10, 4), nv=q(3, 1)),
        cobertera=dict(W=0.22, e=1.2, k=3.0, comba=0.35, arco=-0.08, grosor=0.03, raquis=0.02, nu=q(10, 4), nv=q(3, 1)),
        remera=dict(W=0.068, e=1.2, k=5.0, comba=0.5, arco=-0.03, grosor=0.012, asim=0.38, sable=0.05, raquis=0.012,
                    nu=q(16, 6), nv=q(3, 1)),
        secundaria=dict(W=0.11, e=1.2, k=4.0, comba=0.35, arco=-0.04, grosor=0.016, asim=0.2, sable=0.04, raquis=0.014,
                        nu=q(12, 5), nv=q(3, 1)),
        rectriz=dict(W=0.085, e=1.3, k=4.5, comba=0.3, arco=-0.03, grosor=0.014, raquis=0.014, nu=q(16, 6), nv=q(3, 1)),
    )
    cuerpo_m, vuelo_m = materiales()
    out = []
    for nom in TIPOS:
        dd = defs[nom]
        me = malla_pluma('molde_' + nom, **dd)
        co = np.array([v.co[:] for v in me.vertices])
        uvs = np.stack([co[:, 0], 0.5 + co[:, 1] / (2 * dd['W'] * 1.4 + 0.1)], axis=1)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([uvs[l.vertex_index] for l in me.loops], np.float32).ravel())
        me.materials.clear()
        me.materials.append(vuelo_m if nom in ('remera', 'secundaria', 'rectriz') else cuerpo_m)
        ob = nuevo_obj('molde_' + nom, me)
        ob.location = (0, 0, -8)
        ob.hide_render = True
        out.append(ob)
    return out


def materiales():
    if B['modo'] != 'hero':
        m, nt, b, out = cl._mat('mapa')
        vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'tinte'
        em = nt.nodes.new('ShaderNodeEmission')
        nt.links.new(vc.outputs['Color'], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
        return m, m

    def base(nombre, punta):
        m, nt, b, out = cl._mat(nombre)
        N, L = nt.nodes.new, nt.links.new
        vc = N('ShaderNodeVertexColor'); vc.layer_name = 'tinte'
        uv = N('ShaderNodeUVMap'); sx = N('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sx.inputs[0])
        col = vc.outputs['Color']
        if punta:                               # las puntas de alas y cola viran a violeta y lila
            mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = 0.45; mr.inputs[2].default_value = 1.0
            L(sx.outputs['X'], mr.inputs[0])
            mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
            L(mr.outputs[0], next(s for s in mx.inputs if s.identifier == 'Factor_Float'))
            L(col, next(s for s in mx.inputs if s.identifier == 'A_Color'))
            next(s for s in mx.inputs if s.identifier == 'B_Color').default_value = (0.20, 0.10, 0.55, 1)
            col = next(s for s in mx.outputs if s.identifier == 'Result_Color')
        L(col, b.inputs['Base Color'])
        b.inputs['Metallic'].default_value = 0.55 if punta else 0.8
        b.inputs['Roughness'].default_value = 0.42 if punta else 0.27
        # barbas estriadas en espiga, desde el UV de la pluma
        sb = N('ShaderNodeMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = 0.5; L(sx.outputs['Y'], sb.inputs[0])
        ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(sb.outputs[0], ab.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5
        L(ab.outputs[0], ma.inputs[0]); L(sx.outputs['X'], ma.inputs[2])
        cx = N('ShaderNodeCombineXYZ'); L(ma.outputs[0], cx.inputs['X'])
        wv = N('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 110.0 if punta else 50.0
        L(cx.outputs[0], wv.inputs['Vector'])
        bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3
        L(wv.outputs['Fac'], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
        return m
    return base('pluma_cuerpo', False), base('pluma_vuelo', True)


# ------------------------------------------------------------------ árbol de nodos único
def arbol(nombre, mold, superficie, lift=0.16, ruido=1.0, tinte=(0.55, 1.4)):
    nt = bpy.data.node_groups.new(nombre, 'GeometryNodeTree')
    nt.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    nt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = nt.nodes.new, nt.links.new
    _s = pl._s

    def atr(nom, tipo):
        x = N('GeometryNodeInputNamedAttribute'); x.data_type = tipo
        x.inputs['Name'].default_value = nom
        return _s(x.outputs, 'Attribute')

    def azar(tipo, lo, hi, s):
        x = N('FunctionNodeRandomValue'); x.data_type = tipo
        _s(x.inputs, 'Min').default_value = lo; _s(x.inputs, 'Max').default_value = hi
        x.inputs['Seed'].default_value = s
        return _s(x.outputs, 'Value')

    gi, go = N('NodeGroupInput'), N('NodeGroupOutput')
    al = N('FunctionNodeAlignRotationToVector'); al.axis = 'X'; al.pivot_axis = 'Z'
    if superficie:
        di = N('GeometryNodeDistributePointsOnFaces'); di.distribute_method = 'POISSON'
        di.inputs['Distance Min'].default_value = 0.0015
        di.inputs['Density Max'].default_value = pl.DMAX
        L(gi.outputs[0], di.inputs['Mesh']); L(atr('factor', 'FLOAT'), di.inputs['Density Factor'])
        puntos = di.outputs['Points']
        L(di.outputs['Rotation'], al.inputs['Rotation'])
    else:
        mp_ = N('GeometryNodeMeshToPoints'); L(gi.outputs[0], mp_.inputs['Mesh'])
        puntos = mp_.outputs['Points']
        az = N('FunctionNodeAlignRotationToVector'); az.axis = 'Z'
        L(atr('nrm', 'FLOAT_VECTOR'), az.inputs['Vector'])
        L(az.outputs[0], al.inputs['Rotation'])
    L(atr('flujo', 'FLOAT_VECTOR'), al.inputs['Vector'])
    e2r = N('FunctionNodeEulerToRotation')
    r = ruido
    L(azar('FLOAT_VECTOR', (-0.22 * r, -lift - 0.10 * r, -0.15 * r), (0.22 * r, -lift + 0.08 * r, 0.15 * r), 3), e2r.inputs[0])
    rr = N('FunctionNodeRotateRotation'); rr.rotation_space = 'LOCAL'
    L(al.outputs[0], rr.inputs[0]); L(e2r.outputs[0], rr.inputs[1])
    mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    L(atr('talla', 'FLOAT'), mu.inputs[0]); L(azar('FLOAT', 1 - 0.1 * r, 1 + 0.1 * r, 5), mu.inputs[1])
    vm = N('ShaderNodeVectorMath'); vm.operation = 'SCALE'
    L(atr('zona', 'FLOAT_COLOR'), vm.inputs[0]); L(azar('FLOAT', tinte[0], tinte[1], 7), vm.inputs['Scale'])
    st = N('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT_COLOR'; st.domain = 'POINT'
    st.inputs['Name'].default_value = 'tinte'
    L(puntos, st.inputs['Geometry']); L(vm.outputs[0], _s(st.inputs, 'Value'))
    jn = N('GeometryNodeJoinGeometry')
    for k, molde in enumerate(mold):            # un molde por tipo; la zona elige el suyo
        cmp_ = N('ShaderNodeMath'); cmp_.operation = 'COMPARE'
        cmp_.inputs[1].default_value = float(k); cmp_.inputs[2].default_value = 0.5
        L(atr('tipo', 'FLOAT'), cmp_.inputs[0])
        oi = N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = molde
        io = N('GeometryNodeInstanceOnPoints')
        L(st.outputs['Geometry'], io.inputs['Points']); L(cmp_.outputs[0], io.inputs['Selection'])
        L(oi.outputs['Geometry'], io.inputs['Instance'])
        L(rr.outputs[0], io.inputs['Rotation']); L(mu.outputs[0], io.inputs['Scale'])
        L(io.outputs[0], jn.inputs[0])
    rz = N('GeometryNodeRealizeInstances')
    L(jn.outputs[0], rz.inputs['Geometry']); L(rz.outputs[0], go.inputs[0])
    return nt


def emplumar(nombre, malla_guia, mold, superficie, **kw):
    ob = nuevo_obj(nombre, malla_guia)
    m = ob.modifiers.new('plumaje', 'NODES')
    m.node_group = arbol('gn_' + nombre, mold, superficie, **kw)
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    ob.modifiers.clear()
    ob.data = me
    if 'tinte' in me.color_attributes:
        me.color_attributes.active_color = me.color_attributes['tinte']
    suave(me)
    return ob


# ------------------------------------------------------------------ poses
def batido(tau):
    """Ciclo del batido al suspenderse. La punta del ala traza un ocho: el barrido va y vuelve una vez,
    la elevación oscila dos; el ala se invierte girando sobre su eje largo en cada cambio de sentido."""
    s = math.sin(2 * PI * tau)
    return dict(barrido=54 * math.cos(2 * PI * tau), elev=9 + 11 * math.sin(4 * PI * tau),
                cab=90 - 62 * math.copysign(abs(s) ** 0.5, -s))


POSES = dict(
    reposo=dict(inc=45, ala=dict(barrido=10, elev=12, cab=30), mov=dict(barrido=40, elev=6, cab=8), cola=24, cola_baja=12),
    despegue=dict(inc=56, ala=dict(barrido=-12, elev=60, cab=32), cola=52, cola_baja=30),
    vuelo=dict(inc=16, ala=dict(barrido=-4, elev=6, cab=16), mov=dict(barrido=10, elev=44, cab=14), cola=9, cola_baja=-4),
    giro=dict(inc=40, ala=dict(barrido=-18, elev=58, cab=38), ala_der=dict(barrido=26, elev=-6, cab=14),
              cola=48, cola_baja=18, cola_giro=38, raiz=(-34, 0, 28)),
)


def construir(pose):
    p = dict(pose)
    C = Cuerpo(p['inc'])
    mold = moldes(B['lod'])
    plano = B['modo'] != 'hero'
    kw = dict(ruido=0.0 if plano else 1.0, tinte=(1.0, 1.0) if plano else (0.55, 1.4))
    partes = {}
    cuerpo = malla_cuerpo(C)
    piel = cuerpo
    partes['piel'] = piel
    partes['plumaje_cuerpo'] = emplumar('plumaje_cuerpo', cuerpo.data.copy(), mold, True, **kw)
    # pico y ojos
    pl.B0, pl.OJOS = C.B0, C.ojos
    comunes = pl.pico_y_ojos()
    # alas: una sola malla realizada, dos objetos (el derecho es su espejo); la pose es la matriz del objeto
    me_ala = emplumar('ala_tmp', guia('guia_ala', reg_ala()), mold, False, lift=0.0, **dict(kw, ruido=0.0)).data
    bpy.data.objects.remove(bpy.data.objects['ala_tmp'], do_unlink=True)
    alas = []
    for lado, sgn in (('izq', 1), ('der', -1)):
        esp_m = vacio('espejo_' + lado, Matrix.Diagonal((1, sgn, 1, 1)))
        po = p.get('ala_' + lado, p['ala'])
        ala = nuevo_obj('ala_' + lado, me_ala, padre=esp_m, M=M_ala(C.hombro, po))
        mov = p.get('mov')
        if mov and float(B['blur']) > 0:
            ala.rotation_mode = 'QUATERNION'
            previo = None
            for fr, k in ((0, -1), (1, 0), (2, 1)):
                q = M_ala(C.hombro, {c_: po[c_] + k * mov.get(c_, 0) for c_ in ('barrido', 'elev', 'cab')}).to_quaternion()
                if previo is not None and q.dot(previo) < 0:
                    q.negate()
                previo = q.copy()
                ala.rotation_quaternion = q
                ala.keyframe_insert('rotation_quaternion', frame=fr)
        alas.append(ala)
        partes['ala_' + lado] = ala
    # cola: 10 rectrices; abre, baja y gira como timón
    cola = emplumar('cola', guia('guia_cola', reg_cola(p['cola'])), mold, False, lift=0.0, **dict(kw, ruido=0.0))
    x = -C.a * math.cos(rad(p['cola_baja'])) - C.d * math.sin(rad(p['cola_baja']))
    z = C.d * math.cos(rad(p['cola_baja'])) - C.a * math.sin(rad(p['cola_baja']))
    cola.matrix_basis = cl.marco(x, np.cross(z, x), z, C.raiz_cola) @ Matrix.Rotation(rad(p.get('cola_giro', 0)), 4, 'X')
    partes['cola'] = cola
    if 'raiz' in p:                             # giro: alabeo y guiñada de todo el cuerpo
        rx, ry, rz_ = p['raiz']
        raiz = vacio('raiz', Matrix.Rotation(rad(rz_), 4, 'Z') @ Matrix.Rotation(rad(rx), 4, 'X') @ Matrix.Rotation(rad(ry), 4, 'Y'))
        for o in list(bpy.context.scene.objects):
            if o.parent is None and o is not raiz and not o.name.startswith('molde_'):
                o.parent = raiz
    return C, partes, comunes, mold


# ================================================================== principal
if __name__ == '__main__':
    limpiar()
    rx, ry = [int(v) for v in B['res'].split('x')]
    blur = float(B['blur'])
    preparar(res=(rx, ry), muestras=int(B['spp']), blur=blur, fondo=(0.0025, 0.0032, 0.006))
    if B['modo'] != 'hero':
        bpy.context.scene.view_settings.view_transform = 'Standard'
    # luz de la lámina: principal lateral neutra, contraluz cálido rosado, borde frío violeta
    luz((1.9, -1.3, 1.25), (0.05, 0, -0.05), 190, tam=0.5, color=(1.0, 0.97, 0.94), nombre='principal')
    luz((-1.3, 1.9, 1.0), (0, 0, 0.0), 330, tam=0.4, color=(1.0, 0.70, 0.78), nombre='contraluz')
    luz((0.2, 1.6, -1.4), (0, 0, -0.2), 110, tam=1.2, color=(0.45, 0.50, 1.0), nombre='borde_bajo')
    luz((-1.0, -2.2, -0.2), (0, 0, -0.1), 6, tam=3.0, color=(0.6, 0.7, 1.0), nombre='relleno')
    nombre = B['pose']
    if nombre == 'tira':
        # 8 cuadros del batido en ocho: el ave se construye una vez; solo cambia la rotación del ala en el hombro
        C, partes, comunes, mold = construir(dict(POSES['reposo'], mov=None))
        az, el, op, cx, cy, cz = B['vistas'].split(',')
        le, di = op.split(':')
        camara((float(cx), float(cy), float(cz)), az=float(az), el=float(el), lente=float(le), dist=float(di))
        rutas = []
        for k in range(8):
            for lado in ('izq', 'der'):
                partes['ala_' + lado].matrix_basis = M_ala(C.hombro, batido(k / 8))
            r = '%s_%d.png' % (B['out'], k)
            render(r)
            rutas.append(r)
        montar(rutas, 4, B['montar'])
        print('BATIDO', [batido(k / 8) for k in range(8)])
        sys.exit(0)
    pose = dict(POSES['reposo'], ala=batido(float(nombre.split(':')[1]) / 8), mov=None) if nombre.startswith('batido') else POSES[nombre]
    t0 = time.time()
    C, partes, comunes, mold = construir(pose)
    t_con = round(time.time() - t0, 1)
    rutas = []
    varias = ';' in B['vistas']
    for i, v in enumerate(B['vistas'].split(';')):
        az, el, op, cx, cy, cz = v.split(',')
        le, di = op.split(':')
        cam = camara((float(cx), float(cy), float(cz)), az=float(az), el=float(el), lente=float(le), dist=float(di))
        r = B['out'] + ('_%d.png' % i if varias else '.png')
        render(r)
        bpy.data.objects.remove(cam, do_unlink=True)
    if B['medir'] == '1':
        med = dict(lod=B['lod'], construir_s=t_con, densidad=float(B['dens']),
                   triangulos={k: pl.tris(o) for k, o in partes.items()},
                   moldes={o.name.replace('molde_', ''): pl.tris(o) for o in mold})
        med['triangulos']['ala_der'] = med['triangulos']['ala_izq']
        med['triangulos']['pico_y_ojos'] = sum(pl.tris(o) for o in comunes)
        med['triangulos_total'] = sum(med['triangulos'].values())
        me_c = partes['plumaje_cuerpo'].data
        tipo_n = {}
        med['plumas'] = dict(alas_por_ala=len(reg_ala()), cola=len(reg_cola()))
        for o in bpy.context.scene.objects:
            o.hide_render = False
        med['glb'] = pl.exportar('ave-' + B['lod'], [partes['piel'], partes['plumaje_cuerpo'], partes['ala_izq'],
                                                    partes['ala_der'], partes['cola']] + comunes)
        with open('%s/medidas-ave-%s.json' % (AQUI, B['lod']), 'w') as f:
            json.dump(med, f, indent=1, ensure_ascii=False)
        print('MEDIDAS', json.dumps(med, ensure_ascii=False))
