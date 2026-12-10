# ES-0033 (nuevo papel: technical artist de plumaje) — tres técnicas sobre el mismo cuerpo base.
#   1a/1b  plumas instanciadas con Geometry Nodes (malla detallada / malla ligera), realizadas para exportar
#   1c     las mismas instancias SIN realizar (prueba de supervivencia a glTF)
#   2      feather cards: tarjeta de 4 triángulos con alfa y normal map horneados de la pluma detallada
#   3      solo textura: color + oclusión y normal map horneados del plumaje 1a sobre la malla lisa
# Uso: blender -b ... -P plumaje.py -- etapa=1|2|3|4
import sys, os, time, json, struct, math
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))
import bpy
import numpy as np
from criatura_lib import *

A = dict(etapa='1', spp='32')
for a in sys.argv[sys.argv.index('--') + 1:]:
    k, v = a.split('=', 1)
    A[k] = v
SAL = AQUI + '/salida'
TEX = AQUI + '/tex'
GLB = AQUI + '/glb'
for d_ in (SAL, TEX, GLB):
    os.makedirs(d_, exist_ok=True)
RES = (156, 230)
VISTAS = ((30, 8, 85, 3.3, (0.02, 0, -0.03)), (35, 8, 85, 1.25, (0.15, 0, 0.09)))
DMAX = 135000.0
MED = {}

# ------------------------------------------------------------------ cuerpo base (colibrí natural)
INC = rad(45)
a_ = np.array([math.cos(INC), 0, math.sin(INC)])
d_ = np.array([-math.sin(INC), 0, math.cos(INC)])
Yv = np.array([0, 1.0, 0])


def tor(s, dz=0.0):
    return a_ * s + d_ * dz


NB = tor(0.115)
H = NB + 0.085 * np.array([math.cos(INC * 0.9), 0, math.sin(INC * 0.9)])
hx = np.array([1.0, 0, 0]); hz = np.array([0, 0, 1.0])
B0 = H + 0.058 * hx - 0.006 * hz
OJOS = [H + 0.027 * hx + 0.008 * hz + Yv * s * 0.0445 for s in (1, -1)]
CTRL = [
    (*(H + 0.066 * hx - 0.004 * hz), .014, .014, .014),
    (*(H + 0.040 * hx), .045, .046, .042),
    (*H, .064, .066, .060),
    (*((H + NB) / 2), .055, .054, .056),
    (*NB, .066, .060, .074),
    (*tor(0.06, 0.004), .088, .076, .104),
    (*tor(0.0), .098, .080, .128),
    (*tor(-0.08), .082, .072, .096),
    (*tor(-0.155), .054, .052, .056),
    (*tor(-0.21), .036, .036, .034),
    (*tor(-0.255), .018, .020, .016),
]
ZONA = dict(dorso=(0.010, 0.050, 0.17), corona=(0.02, 0.16, 0.75), gorguera=(0.03, 0.22, 0.85),
            pecho=(0.20, 0.22, 0.26), vientre=(0.035, 0.045, 0.075), blanco=(0.55, 0.58, 0.62))


def zona(t, th):
    dorsal = math.sin(th)
    if 0.195 < t < 0.24 and abs(math.cos(th)) > 0.9 and 0.10 < dorsal < 0.42:
        return 'blanco'
    if 0.42 <= t < 0.60 and dorsal < -0.35:
        return 'pecho'
    if t < 0.30:
        if dorsal > 0.15:
            return 'corona'
        if t > 0.10 and dorsal < -0.05:
            return 'gorguera'
        return 'dorso'
    if t < 0.42 and dorsal < -0.5:
        return 'gorguera'
    if dorsal < -0.35:
        return 'vientre'
    return 'dorso'


def talla(t):
    return float(np.interp(t, [0.0, 0.12, 0.3, 0.45, 0.7, 0.9, 1.0], [0.007, 0.013, 0.019, 0.026, 0.034, 0.042, 0.046]))


def cuerpo_base(n=72, seg=32):
    """Malla lisa con UV (u = vuelta, v = largo) y los campos que guían el plumaje:
    flujo (vector), talla (tamaño por zona), factor (densidad por pterilo), zona (color)."""
    esp = Espina(CTRL, n=n)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(esp.P, axis=0), axis=1))])
    arc /= arc[-1]
    verts, uv, flujo, tall, fac, col = [], [], [], [], [], []
    for i in range(n):
        t = i / (n - 1)
        ry, ru, rd = esp.R[i]
        for j in range(seg + 1):
            th = 2 * PI * (j % seg) / seg
            c, s_ = math.cos(th), math.sin(th)
            p = esp.P[i] + esp.S[i] * ry * c + esp.U[i] * (ru if s_ >= 0 else rd) * s_
            verts.append(p)
            uv.append((j / seg, arc[i]))
            # campo de flujo: hacia la cola, cayendo hacia el vientre en los flancos
            f = esp.T[i] - 0.28 * abs(c) * esp.U[i]
            flujo.append(f / np.linalg.norm(f))
            l = talla(t)
            tall.append(l)
            # pterilos: tracto dorsal y ventrales densos; apterios ralos en la línea media ventral y el flanco
            tr = 1.0
            if abs(th - 1.5 * PI) < rad(8) and t > 0.3:
                tr = 0.4
            if t > 0.45 and t < 0.8 and rad(18) < abs(th - 1.5 * PI) - rad(50) < rad(34):
                tr = 0.45
            if t > 0.975 or (p - B0).dot(hx) > 0.014:
                tr = 0.0
            for o in OJOS:
                if np.linalg.norm(p - o) < 0.016:
                    tr = 0.0
            fac.append(min(1.0, tr * 6.45 / (l * l) / DMAX))
            col.append((*ZONA[zona(t, th)], 1.0))
    caras = []
    for i in range(n - 1):
        for j in range(seg):
            q = i * (seg + 1) + j
            caras.append((q, q + 1, q + seg + 2, q + seg + 1))
    c1 = len(verts)
    verts.append(esp.P[-1]); uv.append((0.5, 1.0)); flujo.append(esp.T[-1]); tall.append(0.04); fac.append(0.0)
    col.append((*ZONA['dorso'], 1.0))
    for j in range(seg):
        q = (n - 1) * (seg + 1) + j
        caras.append((c1, q + 1, q))
    me = malla_de('cuerpo', verts, caras)
    capa = me.uv_layers.new(name='UVMap')
    capa.data.foreach_set('uv', np.array([uv[l.vertex_index] for l in me.loops], np.float32).ravel())
    me.attributes.new('flujo', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(flujo, np.float32).ravel())
    me.attributes.new('talla', 'FLOAT', 'POINT').data.foreach_set('value', np.array(tall, np.float32))
    me.attributes.new('factor', 'FLOAT', 'POINT').data.foreach_set('value', np.array(fac, np.float32))
    me.attributes.new('zona', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.array(col, np.float32).ravel())
    ob = nuevo_obj('cuerpo', me)
    me.materials.append(mat_simple('piel', (0.012, 0.018, 0.035), rough=0.5))
    return ob


def pico_y_ojos():
    mp_ = mat_simple('pico', (0.006, 0.006, 0.008), rough=0.22)
    mo = mat_simple('ojo', (0.002, 0.002, 0.003), rough=0.05)
    sup, inf = [], []
    for i in range(6):
        u = i / 5
        c = B0 + hx * 0.25 * u + hz * (-0.018 * u * u)
        r = 0.0125 * (1 - u) ** 0.8 + 0.0022
        sup.append((*(c + hz * 0.002 * (1 - u)), r, r * 0.9, r * 0.45))
        if u <= 0.97:
            inf.append((*(c - hz * (0.0065 * (1 - u) + 0.0012)), r * 0.82, r * 0.35, r * 0.75))
    objs = []
    for nom, ct in (('pico_sup', sup), ('pico_inf', inf)):
        o, _ = tubo(nom, ct, n=16, seg=8)
        o.data.materials.append(mp_)
        objs.append(o)
    for i, c in enumerate(OJOS):
        o = esfera('ojo%d' % i, c, 0.0125, None, seg=12)
        o.data.materials.append(mo)
        objs.append(o)
    return objs


# ------------------------------------------------------------------ plumas, tarjeta, materiales
def pluma(nombre, nu, nv):
    me = malla_pluma(nombre, W=0.36, e=1.4, k=2.3, comba=0.32, arco=-0.12, grosor=0.04, raquis=0.02, nu=nu, nv=nv)
    me.materials.clear()
    ob = nuevo_obj(nombre, me)
    ob.location = (0, 0, -5)          # fuera de cuadro: solo sirve de molde para las instancias
    return ob


def tarjeta(nombre='tarjeta', W=0.42, curva=-0.12):
    verts, uv = [], []
    for i in range(3):
        u = i / 2
        for v in (-1, 1):
            verts.append((u, v * W, curva * u * u))
            uv.append((u, (v + 1) / 2))
    me = malla_de(nombre, verts, [(0, 2, 3, 1), (2, 4, 5, 3)], recalc=False)
    capa = me.uv_layers.new(name='UVMap')
    capa.data.foreach_set('uv', np.array([uv[l.vertex_index] for l in me.loops], np.float32).ravel())
    ob = nuevo_obj(nombre, me)
    ob.location = (0, 0, -5)
    return ob


def tris(ob):
    return int(sum(len(p.vertices) - 2 for p in ob.data.polygons))


def mat_tinte(nombre='pluma_tinte'):
    """Material que viaja a glTF: color por vértice («tinte») + metal y rugosidad constantes."""
    m, nt, b, out = _mat_(nombre)
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'tinte'
    nt.links.new(vc.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.6
    b.inputs['Roughness'].default_value = 0.32
    return m


def _mat_(nombre):
    import criatura_lib
    return criatura_lib._mat(nombre)


def img_nueva(nombre, w, h, color=False, alfa=False):
    im = bpy.data.images.new(nombre, w, h, alpha=alfa, float_buffer=False)
    if not color:
        im.colorspace_settings.name = 'Non-Color'
    return im


def guardar_img(im, ruta):
    im.filepath_raw = ruta
    im.file_format = 'PNG'
    im.save()
    return os.path.getsize(ruta)


def px(im):
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)


def hornear(tipo, activo, fuentes, im, extr, dist=0.0, muestras=4, margen=4):
    sc = bpy.context.scene
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for f in fuentes:
        f.select_set(True)
    activo.select_set(True)
    bpy.context.view_layer.objects.active = activo
    nt = activo.data.materials[0].node_tree
    nodo = nt.nodes.get('horno') or nt.nodes.new('ShaderNodeTexImage')
    nodo.name = 'horno'
    nodo.image = im
    nt.nodes.active = nodo
    prev = sc.cycles.samples
    sc.cycles.samples = muestras
    t0 = time.time()
    bpy.ops.object.bake(type=tipo, use_selected_to_active=True, cage_extrusion=extr, max_ray_distance=dist,
                        margin=margen, use_clear=True)
    sc.cycles.samples = prev
    return round(time.time() - t0, 1)


# ------------------------------------------------------------------ Geometry Nodes
def _s(sockets, nombre):
    return next(s for s in sockets if s.name == nombre and s.enabled)


def arbol(nombre, molde, realizar=True, lift=0.18, sem=1):
    nt = bpy.data.node_groups.new(nombre, 'GeometryNodeTree')
    nt.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    nt.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N, L = nt.nodes.new, nt.links.new

    def atr(nom, tipo):
        x = N('GeometryNodeInputNamedAttribute'); x.data_type = tipo
        x.inputs['Name'].default_value = nom
        return _s(x.outputs, 'Attribute')

    def azar(tipo, lo, hi, s):
        x = N('FunctionNodeRandomValue'); x.data_type = tipo
        _s(x.inputs, 'Min').default_value = lo
        _s(x.inputs, 'Max').default_value = hi
        x.inputs['Seed'].default_value = s
        return _s(x.outputs, 'Value')

    gi, go = N('NodeGroupInput'), N('NodeGroupOutput')
    di = N('GeometryNodeDistributePointsOnFaces'); di.distribute_method = 'POISSON'
    di.inputs['Distance Min'].default_value = 0.0018
    di.inputs['Density Max'].default_value = DMAX
    di.inputs['Seed'].default_value = sem
    L(gi.outputs[0], di.inputs['Mesh'])
    L(atr('factor', 'FLOAT'), di.inputs['Density Factor'])
    # orientación: Z a la normal, X al campo de flujo, y se alza un poco con ruido pluma a pluma
    al = N('FunctionNodeAlignRotationToVector'); al.axis = 'X'; al.pivot_axis = 'Z'
    L(di.outputs['Rotation'], al.inputs['Rotation'])
    L(atr('flujo', 'FLOAT_VECTOR'), al.inputs['Vector'])
    e2r = N('FunctionNodeEulerToRotation')
    L(azar('FLOAT_VECTOR', (-0.22, -lift - 0.10, -0.15), (0.22, -lift + 0.08, 0.15), 3), e2r.inputs[0])
    rr = N('FunctionNodeRotateRotation'); rr.rotation_space = 'LOCAL'
    L(al.outputs[0], rr.inputs[0]); L(e2r.outputs[0], rr.inputs[1])
    # tamaño por zona
    mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    L(atr('talla', 'FLOAT'), mu.inputs[0]); L(azar('FLOAT', 0.88, 1.12, 5), mu.inputs[1])
    # tinte: color de zona roto pluma a pluma; viaja como color de vértice
    vm = N('ShaderNodeVectorMath'); vm.operation = 'SCALE'
    L(atr('zona', 'FLOAT_COLOR'), vm.inputs[0]); L(azar('FLOAT', 0.5, 1.4, 7), vm.inputs['Scale'])
    st = N('GeometryNodeStoreNamedAttribute'); st.data_type = 'FLOAT_COLOR'; st.domain = 'POINT'
    st.inputs['Name'].default_value = 'tinte'
    L(di.outputs['Points'], st.inputs['Geometry']); L(vm.outputs[0], _s(st.inputs, 'Value'))
    oi = N('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = molde
    io = N('GeometryNodeInstanceOnPoints')
    L(st.outputs['Geometry'], io.inputs['Points']); L(oi.outputs['Geometry'], io.inputs['Instance'])
    L(rr.outputs[0], io.inputs['Rotation']); L(mu.outputs[0], io.inputs['Scale'])
    fin = io.outputs[0]
    if realizar:
        rz = N('GeometryNodeRealizeInstances')
        L(fin, rz.inputs['Geometry'])
        fin = rz.outputs[0]
    L(fin, go.inputs[0])
    return nt


def plumaje_gn(cuerpo, molde, nombre, mat, realizar=True, congelar=True):
    molde.data.materials.clear()
    molde.data.materials.append(mat)
    ob = nuevo_obj(nombre, cuerpo.data.copy())
    ob.data.materials.clear()
    m = ob.modifiers.new('plumaje', 'NODES')
    m.node_group = arbol('gn_' + nombre, molde, realizar)
    if congelar:
        t0 = time.time()
        deps = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
        ob.modifiers.clear()
        ob.data = me
        if 'tinte' in me.color_attributes:
            me.color_attributes.active_color = me.color_attributes['tinte']
            me.color_attributes.render_color_index = list(me.color_attributes.keys()).index('tinte')
        suave(me)
        return ob, round(time.time() - t0, 2)
    return ob, 0.0


# ------------------------------------------------------------------ medir, exportar, fotografiar
def leer_glb(ruta):
    b = open(ruta, 'rb').read()
    ln, typ = struct.unpack('<II', b[12:20])
    js = json.loads(b[20:20 + ln])
    t, v, colv = 0, 0, False
    for m in js.get('meshes', []):
        for p in m['primitives']:
            if 'indices' in p:
                t += js['accessors'][p['indices']]['count'] // 3
            v += js['accessors'][p['attributes']['POSITION']]['count']
            colv = colv or any(k.startswith('COLOR_') for k in p['attributes'])
    return dict(bytes=len(b), triangulos_en_archivo=t, vertices=v, mallas=len(js.get('meshes', [])),
                nodos=len(js.get('nodes', [])), imagenes=len(js.get('images', [])),
                color_de_vertice=colv, alfa=[m.get('alphaMode', 'OPAQUE') for m in js.get('materials', [])],
                extensiones=js.get('extensionsUsed', []))


def exportar(nombre, objs, **extra):
    ruta = '%s/%s.glb' % (GLB, nombre)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    kw = dict(filepath=ruta, export_format='GLB', use_selection=True, export_apply=True, export_vertex_color='MATERIAL')
    kw.update(extra)
    t0 = time.time()
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError as ex:
        print('AVISO exportador, se reintenta sin opciones nuevas:', ex)
        for k in list(extra) + ['export_vertex_color']:
            kw.pop(k, None)
        bpy.ops.export_scene.gltf(**kw)
    r = leer_glb(ruta)
    r['exportar_s'] = round(time.time() - t0, 1)
    print('GLB', nombre, r)
    return r


def luces():
    luz((1.9, -1.3, 1.25), (0.05, 0, -0.05), 170, tam=0.5, color=(1.0, 0.97, 0.94), nombre='principal')
    luz((-1.3, 1.9, 0.9), (0, 0, -0.2), 300, tam=0.4, color=(0.62, 0.78, 1.0), nombre='borde')
    luz((0.2, 1.6, -1.4), (0, 0, -0.4), 80, tam=1.2, color=(0.5, 0.68, 1.0), nombre='borde_bajo')
    luz((-1.0, -2.2, -0.2), (0, 0, -0.2), 5, tam=3.0, color=(0.6, 0.7, 1.0), nombre='relleno')


def fotos(pref, ocultar=()):
    for o in ocultar:
        o.hide_render = True
    ts = []
    for i, (az, el, le, di, c) in enumerate(VISTAS):
        cam = camara(c, az=az, el=el, lente=le, dist=di)
        t0 = time.time()
        render('%s/%s_%d.png' % (SAL, pref, i))
        ts.append(round(time.time() - t0, 1))
        bpy.data.objects.remove(cam, do_unlink=True)
    for o in ocultar:
        o.hide_render = False
    return ts


def inicio():
    limpiar()
    preparar(res=RES, muestras=int(A['spp']), fondo=(0.0025, 0.0032, 0.006))
    luces()
    cuerpo = cuerpo_base()
    return cuerpo, pico_y_ojos()


def guardar(etapa):
    with open('%s/medidas-etapa%s.json' % (AQUI, etapa), 'w') as f:
        json.dump(MED, f, indent=1, ensure_ascii=False)
    print('MEDIDAS', json.dumps(MED, ensure_ascii=False))


# ================================================================== etapas
et = A['etapa'] if __name__ == '__main__' else ''
if et == '1':
    cuerpo, comunes = inicio()
    MED['base'] = dict(triangulos=tris(cuerpo) + sum(tris(o) for o in comunes))
    MED['base'].update(exportar('0-base', [cuerpo] + comunes))
    mt = mat_tinte()
    alta, baja = pluma('pluma_alta', 10, 3), pluma('pluma_baja', 4, 1)
    MED['pluma'] = dict(triangulos_alta=tris(alta), triangulos_baja=tris(baja))
    for clave, molde in (('1a', alta), ('1b', baja)):
        ob, tg = plumaje_gn(cuerpo, molde, 'plumaje_' + clave, mt)
        n_pl = tris(ob) // tris(molde)
        MED[clave] = dict(tecnica='Geometry Nodes, instancias realizadas', plumas=n_pl, triangulos_plumaje=tris(ob),
                          triangulos_total=tris(ob) + MED['base']['triangulos'], evaluar_nodos_s=tg)
        MED[clave]['render_s'] = fotos('r_' + clave, ocultar=[alta, baja])
        MED[clave]['glb'] = exportar(clave, [cuerpo, ob] + comunes)
        bpy.data.objects.remove(ob, do_unlink=True)
    # 1c: el modificador de nodos sin realizar; el exportador aplica modificadores
    ob, _ = plumaje_gn(cuerpo, alta, 'plumaje_1c', mt, realizar=False, congelar=False)
    MED['1c'] = dict(tecnica='Geometry Nodes SIN realizar instancias', glb=exportar('1c-sin-realizar', [cuerpo, ob] + comunes))
    try:
        MED['1c']['glb_con_export_gn_mesh'] = exportar('1c-gn-mesh', [cuerpo, ob] + comunes, export_gn_mesh=True)
    except Exception as ex:
        MED['1c']['glb_con_export_gn_mesh'] = 'error: %s' % ex
    guardar(1)

elif et == '2':
    cuerpo, comunes = inicio()
    alta = pluma('pluma_alta', 10, 3)
    alta.location = (0, 0, 0)
    tj = tarjeta()
    tj.location = (0, 0, 0)
    plano = tarjeta('plano_horno', curva=0.0)      # el horneado se hace sobre la tarjeta plana
    plano.location = (0, 0, 0)
    m, nt, b, out = _mat_('tarjeta')
    plano.data.materials.append(m)
    em = mat_emision('blanco_emisor', (1, 1, 1), 1.0)
    alta.data.materials.append(em)
    bpy.context.view_layer.update()
    W_, H_ = 256, 256
    im_n = img_nueva('pluma_normal', W_, H_)
    im_m = img_nueva('pluma_mascara', W_, H_)
    MED['2'] = dict(tecnica='feather cards con alfa y normal map horneados', textura_px=[W_, H_])
    MED['2']['hornear_normal_s'] = hornear('NORMAL', plano, [alta], im_n, 0.35)
    MED['2']['hornear_mascara_s'] = hornear('EMIT', plano, [alta], im_m, 0.35)
    mk = px(im_m)
    ca = np.ones_like(mk)
    ca[..., 3] = np.clip(mk[..., 0], 0, 1)
    im_c = img_nueva('pluma_color', W_, H_, color=True, alfa=True)
    im_c.alpha_mode = 'STRAIGHT'
    im_c.pixels.foreach_set(ca.ravel())
    MED['2']['png_normal_bytes'] = guardar_img(im_n, TEX + '/pluma_normal.png')
    MED['2']['png_color_alfa_bytes'] = guardar_img(im_c, TEX + '/pluma_color.png')
    MED['2']['cobertura_alfa'] = round(float((ca[..., 3] > 0.5).mean()), 3)
    # material de la tarjeta: tinte por vértice x textura; alfa recortado; normal map
    N, L = nt.nodes.new, nt.links.new
    vc = N('ShaderNodeVertexColor'); vc.layer_name = 'tinte'
    tc = N('ShaderNodeTexImage'); tc.image = im_c
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    next(s for s in mx.inputs if s.identifier == 'Factor_Float').default_value = 1.0
    L(vc.outputs['Color'], next(s for s in mx.inputs if s.identifier == 'A_Color'))
    L(tc.outputs['Color'], next(s for s in mx.inputs if s.identifier == 'B_Color'))
    L(next(s for s in mx.outputs if s.identifier == 'Result_Color'), b.inputs['Base Color'])
    rd = N('ShaderNodeMath'); rd.operation = 'ROUND'
    L(tc.outputs['Alpha'], rd.inputs[0]); L(rd.outputs[0], b.inputs['Alpha'])
    tn = N('ShaderNodeTexImage'); tn.image = im_n
    nm = N('ShaderNodeNormalMap')
    L(tn.outputs['Color'], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = 0.6
    b.inputs['Roughness'].default_value = 0.32
    m.use_backface_culling = False
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    alta.location = (0, 0, -5); plano.location = (0, 0, -5); tj.location = (0, 0, -5)
    ob, tg = plumaje_gn(cuerpo, tj, 'plumaje_2', m)
    MED['2'].update(plumas=tris(ob) // tris(tj), triangulos_plumaje=tris(ob),
                    triangulos_total=tris(ob) + tris(cuerpo) + sum(tris(o) for o in comunes), evaluar_nodos_s=tg)
    MED['2']['render_s'] = fotos('r_2', ocultar=[alta, plano, tj])
    MED['2']['glb'] = exportar('2', [cuerpo, ob] + comunes)
    guardar(2)

elif et == '3':
    cuerpo, comunes = inicio()
    alta = pluma('pluma_alta', 10, 3)
    mt = mat_tinte()
    plum, tg = plumaje_gn(cuerpo, alta, 'plumaje_1a', mt)
    T_ = int(A.get('tex', '1024'))
    MED['3'] = dict(tecnica='solo textura: color+oclusión y normal map horneados de 1a sobre la malla lisa',
                    textura_px=[T_, T_], triangulos_fuente=tris(plum))
    m, nt, b, out = _mat_('cuerpo_horneado')
    cuerpo.data.materials.clear()
    cuerpo.data.materials.append(m)
    im_n = img_nueva('cuerpo_normal', T_, T_)
    im_e = img_nueva('cuerpo_tinte', T_, T_, color=True)
    im_o = img_nueva('cuerpo_oclusion', T_, T_)
    MED['3']['hornear_normal_s'] = hornear('NORMAL', cuerpo, [plum], im_n, 0.03, dist=0.07, margen=8)
    MED['3']['hornear_oclusion_s'] = hornear('AO', cuerpo, [plum], im_o, 0.03, dist=0.07, muestras=16, margen=8)
    me_em, nte, be, oute = _mat_('tinte_emisor')
    vc = nte.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'tinte'
    emi = nte.nodes.new('ShaderNodeEmission')
    nte.links.new(vc.outputs['Color'], emi.inputs[0]); nte.links.new(emi.outputs[0], oute.inputs[0])
    plum.data.materials.clear(); plum.data.materials.append(me_em)
    MED['3']['hornear_color_s'] = hornear('EMIT', cuerpo, [plum], im_e, 0.03, dist=0.07, margen=8)
    co, ao = px(im_e), px(im_o)
    co[..., :3] *= (0.25 + 0.75 * ao[..., :1])
    co[..., 3] = 1
    im_c = img_nueva('cuerpo_color', T_, T_, color=True)
    im_c.pixels.foreach_set(co.ravel())
    MED['3']['png_normal_bytes'] = guardar_img(im_n, TEX + '/cuerpo_normal.png')
    MED['3']['png_color_bytes'] = guardar_img(im_c, TEX + '/cuerpo_color.png')
    N, L = nt.nodes.new, nt.links.new
    tc = N('ShaderNodeTexImage'); tc.image = im_c
    L(tc.outputs['Color'], b.inputs['Base Color'])
    tn = N('ShaderNodeTexImage'); tn.image = im_n
    nm = N('ShaderNodeNormalMap')
    L(tn.outputs['Color'], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = 0.6
    b.inputs['Roughness'].default_value = 0.32
    MED['3']['triangulos_total'] = tris(cuerpo) + sum(tris(o) for o in comunes)
    MED['3']['render_s'] = fotos('r_3', ocultar=[alta, plum])
    MED['3']['glb'] = exportar('3', [cuerpo] + comunes)
    guardar(3)

elif et == '4':
    # lo que sobrevive: se reimporta cada GLB en una escena vacía y se fotografía con la misma luz
    for clave, arch in (('1a', '1a'), ('1b', '1b'), ('2', '2'), ('3', '3'), ('1c', '1c-sin-realizar')):
        limpiar()
        preparar(res=RES, muestras=int(A['spp']), fondo=(0.0025, 0.0032, 0.006))
        luces()
        bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (GLB, arch))
        mallas = [o for o in bpy.context.scene.objects if o.type == 'MESH']
        MED[clave] = dict(reimportado_triangulos=sum(tris(o) for o in mallas), reimportado_objetos=len(mallas),
                          render_s=fotos('g_' + clave))
    for i, nom in ((0, 'general'), (1, 'detalle')):
        orden = ['r_1a', 'r_1b', 'r_2', 'r_3', 'g_1a', 'g_1b', 'g_2', 'g_3']
        montar(['%s/%s_%d.png' % (SAL, o, i) for o in orden], 4, '%s/entrega/plumaje-%s.png' % (os.path.dirname(AQUI), nom))
    guardar(4)
