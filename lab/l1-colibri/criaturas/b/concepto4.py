# ES-0033 — Concepto 4: «Criatura de dos medios».
# Colibrí por postura, pico y suspensión; piel de gel con estructura interna; alas-membrana
# gruesas con nervaduras; plumaje reducido a cresta y collar; tentáculo ventral desde el pecho.
import math, random
import numpy as np
import bpy
from mathutils import Matrix, Vector
from criatura_lib import *
from concepto3 import M_ala

BASE = dict(
    inc=45.0, cuello=0.9, lcuello=0.088, cabeceo=0.0,
    pico=0.27, pico_curva=0.02,
    ten_L=0.95, ten_curv=[-40, 30, 120, 300, 620], ten_lat=0.03, ten_phi=-28.0,
    aleta=dict(barrido=6, elev=16, cab=14, tors=-34, flex=0.35),
    al_b=0.47, al_c=0.17, al_flecha=0.36, al_onda=0.018, al_fase=0.0, al_grosor=0.05,
    cresta=1.0, collar=1.0, cola_pala=1.0,
)


def materiales():
    return dict(
        gel=mat_gel('gel', tinte=(0.78, 0.90, 1.0), rough=0.27, vol=(0.40, 0.66, 1.0), dens=7.0, aniso=0.6, coat=0.2),
        arcilla=mat_simple('arcilla4', (0.35, 0.36, 0.38), rough=0.6),
        interior=mat_simple('interior', (0.16, 0.30, 0.70), rough=0.45,
                            **{'Subsurface Weight': 0.4, 'Subsurface Radius': (0.01, 0.015, 0.02)}),
        pluma=mat_simple('pluma4', (0.45, 0.68, 1.0), rough=0.28,
                         **{'Subsurface Weight': 0.3, 'Subsurface Radius': (0.01, 0.02, 0.04),
                            'Transmission Weight': 0.9, 'Coat Weight': 0.3, 'Coat Roughness': 0.15}),
        pico=mat_simple('pico4', (0.004, 0.008, 0.022), rough=0.12, **{'Coat Weight': 0.8, 'Coat Roughness': 0.05}),
        ojo=mat_simple('ojo4', (0.001, 0.001, 0.002), rough=0.03, **{'Coat Weight': 1.0, 'Coat Roughness': 0.02}),
        ventosa=mat_simple('ventosa4', (0.75, 0.86, 1.0), rough=0.3,
                           **{'Subsurface Weight': 1.0, 'Subsurface Radius': (0.005, 0.008, 0.012), 'Coat Weight': 0.4}),
    )


def _aleta_fn(p):
    b, c0, fl = p['al_b'], p['al_c'], p['al_flecha']
    tors, flex = p['aleta']['tors'], p['aleta']['flex']

    def medio(u, v):
        """Punto de la superficie media y grosor en (cuerda u, envergadura v)."""
        y = b * (v * 1.06 - 0.06)
        x_le = 0.062 - fl * b * max(v, 0) ** 1.7
        c = c0 * (max(1 - v, 0) ** 0.72) * (1 + 0.28 * math.sin(PI * min(max(v, 0), 1))) + 0.005
        x = x_le - c * u
        z = p['al_onda'] * max(v, 0) * u ** 1.6 * math.sin(2 * PI * (2.6 * v + p['al_fase']))
        z += 0.10 * c * u * (1 - u)                       # comba de perfil
        g = (p['al_grosor'] * max(1 - v, 0) ** 1.25 + 0.009) * (2.3 * math.sqrt(u) * (1 - u) ** 1.1) + 0.0075
        # torsión en ocho: gira alrededor del borde de ataque, más hacia la punta
        yy = max(y, 0.0)
        Rl = Matrix.Rotation(math.atan(2 * flex * yy), 3, 'X') @ Matrix.Rotation(-rad(tors) * (yy / b) ** 1.3, 3, 'Y')
        q = Vector((x_le, y, flex * yy * yy)) + Rl @ Vector((x - x_le, 0, z))
        nz = Rl @ Vector((0, 0, 1))
        return np.array(q), np.array(nz), g
    return medio


def malla_aleta(p, nu=12, nv=34):
    medio = _aleta_fn(p)
    verts, caras = [], []
    seg = 2 * nu
    for i in range(nv + 1):
        v = i / nv
        v = 1 - (1 - v) ** 1.3 * 1.0 if i < nv else 0.995
        anillo_t, anillo_b = [], []
        for j in range(nu + 1):
            u = (j / nu) ** 1.6                      # más cortes cerca del borde de ataque
            q, nz, g = medio(u, v)
            anillo_t.append(q + nz * g * 0.5)
            anillo_b.append(q - nz * g * 0.5)
        verts += anillo_t[:-1] + anillo_b[:0:-1]
    for i in range(nv):
        for j in range(seg):
            a_ = i * seg + j
            b_ = i * seg + (j + 1) % seg
            caras.append((a_, b_, b_ + seg, a_ + seg))
    c0 = len(verts); verts.append(np.mean(verts[:seg], axis=0))
    c1 = len(verts); verts.append(np.mean(verts[nv * seg:(nv + 1) * seg], axis=0))
    for j in range(seg):
        caras.append((c0, (j + 1) % seg, j))
        caras.append((c1, nv * seg + j, nv * seg + (j + 1) % seg))
    return malla_de('aleta', verts, caras)


NERVIOS = (0.26, 0.46, 0.64, 0.80, 0.93)


def nervios(p, radio0, radio1, n=5):
    """Radios de la membrana: del arranque carnoso al borde de fuga."""
    medio = _aleta_fn(p)
    out = []
    for vk in NERVIOS[:n]:
        ctrl = []
        for i in range(9):
            q_ = i / 8
            u = 0.10 + 0.84 * q_ ** 1.15
            v = 0.01 + (vk - 0.01) * q_ ** 0.8
            pt, nz, g = medio(u, v)
            r = radio0 + (radio1 - radio0) * q_
            ctrl.append((*pt, r, r, r))
        out.append(ctrl)
    return out


def construir(p_in=None, detalle=2, sem=5, fundir_aletas=True):
    """detalle 0 = silueta; 1 = volumen fundido (arcilla); 2 = gel + estructura interna + cresta y collar."""
    p = dict(BASE)
    if p_in:
        p.update(p_in)
    rng = random.Random(sem)
    mt = materiales()
    inc = rad(p['inc'])
    a = np.array([math.cos(inc), 0, math.sin(inc)])
    d = np.array([-math.sin(inc), 0, math.cos(inc)])
    Y = np.array([0, 1.0, 0])

    def tor(s, dz=0.0):
        return a * s + d * dz

    nb = tor(0.115)
    ac = inc * p['cuello']
    H = nb + p['lcuello'] * np.array([math.cos(ac), 0, math.sin(ac)])
    hp = rad(p['cabeceo'])
    h = np.array([math.cos(hp), 0, math.sin(hp)])
    hu = np.array([-math.sin(hp), 0, math.cos(hp)])
    kp = p['cola_pala']
    cuerpo_ctrl = [
        (*(H + 0.066 * h - 0.004 * hu), .014, .014, .014),
        (*(H + 0.040 * h), .043, .045, .040),
        (*H, .058, .062, .054),
        (*((H + nb) / 2), .046, .046, .048),
        (*nb, .058, .054, .070),
        (*tor(0.06, 0.004), .078, .070, .100),
        (*tor(0.0), .084, .074, .118),
        (*tor(-0.08), .070, .064, .084),
        (*tor(-0.16), .048, .046, .048),
        (*tor(-0.23), .034, .026, .024),
        (*tor(-0.30, 0.004), .040 * kp + 0.012, .011, .010),      # cola en pala: eco de las rectrices cerradas
        (*tor(-0.39, 0.012), .046 * kp + 0.008, .0075, .007),
        (*tor(-0.45, 0.018), .020 * kp + 0.005, .006, .006),
    ]
    info = dict(H=H, h=h, hu=hu, a=a, d=d)
    mat0 = mt['gel'] if detalle >= 2 else mt['arcilla']
    partes = []
    ob_c, esp_c = tubo('cuerpo', cuerpo_ctrl, n=110, seg=28, mat=mat0)
    partes.append(ob_c)

    # --- tentáculo ventral: es la quilla del pecho que sigue hacia abajo
    raiz = tor(0.0, -0.055)
    pts = tortuga(raiz, p['inc'] + 270 + p['ten_phi'], p['ten_L'], p['ten_curv'], n=46, lat=p['ten_lat'])
    ten_ctrl = []
    for i, q in enumerate(pts):
        s = i / (len(pts) - 1)
        r = 0.004 + 0.027 * (1 - s) ** 0.85 + 0.030 * math.exp(-s / 0.07)
        ten_ctrl.append((*q, r * (1 + 0.25 * math.exp(-s / 0.07)) * 0.92, r, r * 0.85))
    ob_t, esp_t = tubo('tentaculo', ten_ctrl, n=160, seg=18, mat=mat0)
    partes.append(ob_t)
    info['esp_ten'] = esp_t

    # --- aletas-membrana
    hombro = tor(0.045, 0.022) + Y * 0.052
    me_al = malla_aleta(p)
    M = M_ala(hombro, p['aleta'])
    aletas = []
    me_der = me_al.copy()
    for sgn in (1, -1):
        ob = nuevo_obj('aleta', me_al if sgn > 0 else me_der, mat0)
        Mm = Matrix.Diagonal((1, sgn, 1, 1)) @ M
        ob.data.transform(Mm)
        if sgn < 0:
            ob.data.flip_normals()
        aletas.append(ob)
        for ctrl in nervios(p, 0.0075, 0.0028):
            o, _ = tubo('nervio', ctrl, n=30, seg=8, ref=(0, 0, 1), mat=mat0)
            o.data.transform(Mm)
            aletas.append(o)
    if detalle >= 1:
        for sgn in (1, -1):
            partes.append(elipsoide('hombro', hombro * np.array([1, sgn, 1]) - Y * sgn * 0.012,
                                    a * 0.050, Y * 0.030, d * 0.034))
        if fundir_aletas:
            partes += aletas
        piel = fundir('piel', partes, voxel=0.0036, pasadas=4, mat=mat0)
    else:
        piel = None
    info['piel'] = piel

    # --- pico y ojos
    Lb = p['pico']
    B0 = H + 0.056 * h - 0.006 * hu
    sup, inf = [], []
    for i in range(6):
        u = i / 5
        c = B0 + h * Lb * u + hu * (-p['pico_curva'] * u * u)
        r = 0.012 * (1 - u) ** 0.8 + 0.002
        sup.append((*(c + hu * 0.002 * (1 - u)), r, r * 0.9, r * 0.45))
        if u <= 0.97:
            inf.append((*(c - hu * (0.006 * (1 - u) + 0.001)), r * 0.82, r * 0.35, r * 0.75))
    tubo('pico_sup', sup, n=30, seg=12, mat=mt['pico'])
    tubo('pico_inf', inf, n=30, seg=12, mat=mt['pico'])
    for sgn in (1, -1):
        esfera('ojo', H + 0.026 * h + 0.008 * hu + Y * sgn * 0.043, 0.0125, mt['ojo'])
    if detalle < 1:
        _plumas(p, esp_c, None, mt, rng, H, simple=True)
        return info

    bvh = bvh_de(piel)
    _plumas(p, esp_c, bvh, mt, rng, H)
    if detalle < 2:
        return info

    # --- estructura interna: un cordón que baja del cráneo, recorre el dorso, abraza el pecho
    #     y se prolonga por dentro del tentáculo; radios dentro de las aletas. Opaca, sin emisión.
    mi = mt['interior']
    elipsoide('craneo', H + 0.004 * h, h * 0.036, Y * 0.030, hu * 0.031, mi)
    dorso = []
    for t in np.linspace(0.20, 0.93, 16):
        P, T, S, U, R = esp_c.en(t)
        r = 0.0062 * (1 - 0.75 * (t - 0.2) / 0.73)
        dorso.append((*(P + U * R[1] * 0.42), r, r, r))
    tubo('raquis', dorso, n=70, seg=8, mat=mi)
    cordon = []
    for t, k in ((0.26, 0.15), (0.36, 0.35), (0.47, 0.50), (0.56, 0.52)):
        P, T, S, U, R = esp_c.en(t)
        cordon.append((*(P - U * R[2] * k), 0.007, 0.007, 0.007))
    for s in np.linspace(0.03, 0.93, 30):
        P, T, S, U, R = esp_t.en(s)
        r = max(0.0013, R[1] * 0.30)
        cordon.append((*P, r, r, r))
    tubo('cordon', cordon, n=170, seg=8, mat=mi)
    for t in (0.46, 0.54, 0.62):          # tres arcos finos en el pecho; más se leía como radiografía
        P, T, S, U, R = esp_c.en(t)
        for sgn in (1, -1):
            arco = []
            for th in np.linspace(rad(84), rad(-74), 9):
                s_ = math.sin(th)
                rz = R[1] * 0.42 if s_ >= 0 else R[2] * 0.52
                q = P + S * sgn * R[0] * 0.60 * math.cos(th) + U * rz * s_ - T * 0.012 * (1 - s_)
                arco.append((*q, 0.0016, 0.0016, 0.0016))
            tubo('arco', arco, n=24, seg=6, mat=mi)
    for sgn in (1, -1):
        Mm = Matrix.Diagonal((1, sgn, 1, 1)) @ M
        for ctrl in nervios(p, 0.0034, 0.0011):
            o, _ = tubo('radio', ctrl, n=30, seg=6, ref=(0, 0, 1), mat=mi)
            o.data.transform(Mm)

    # --- ventosas pequeñas y claras en la cara interna del tercio final
    mv = malla_ventosa()
    t, k, n3 = 0.52, 0, 0
    while t < 0.975:
        P, T, S, U, R = esp_t.en(t)
        rv = max(0.0015, R[0] * 0.34 * min(1.0, (t - 0.46) / 0.12))
        th = 1.5 * PI + (0.36 if k % 2 else -0.36)
        dd = S * math.cos(th) + U * math.sin(th)
        loc, nor, idx, dist = bvh.ray_cast(Vector(P), Vector(dd), 1.0)
        if loc is not None:
            n = np.array(nor)
            if n.dot(dd) < 0:
                n = -n
            x = T - n * T.dot(n); x /= np.linalg.norm(x)
            nuevo_obj('ventosa', mv, mt['ventosa'], None, marco(x, np.cross(n, x), n, np.array(loc) - n * rv * 0.1, rv))
            n3 += 1
        t += rv * 1.3 / esp_t.largo
        k += 1
    info['ventosas'] = n3
    return info


def _plumas(p, esp_c, bvh, mt, rng, H, simple=False):
    """Cresta y collar: las únicas plumas, piezas con grosor."""
    mc = malla_pluma('cresta', W=0.15, e=1.3, k=2.6, comba=0.35, arco=-0.05, grosor=0.035, raquis=0.02, nu=12)
    mk = malla_pluma('collar', W=0.24, e=1.4, k=2.4, comba=0.35, arco=-0.08, grosor=0.035, raquis=0.02, nu=10)
    if simple:
        esp = esp_c
        tubo_tmp = nuevo_obj('tmp', tubo_malla('tmp', esp, 16))
        bpy.context.view_layer.update()
        bvh = bvh_de(tubo_tmp)
        bpy.data.objects.remove(tubo_tmp, do_unlink=True)
    kc, kk = p['cresta'], p['collar']
    if kc > 0:
        for i in range(9):
            f = i / 8
            for lado in ((0,) if i % 2 == 0 else (-1, 1)):
                plantar(esp_c, bvh, 0.08 + 0.15 * f, PI / 2 + lado * 0.30, mc, (0.04 + 0.07 * f ** 0.8) * kc,
                        rad(1 + 5 * f), mt['pluma'], giro=lado * 0.3)
    if kk > 0:
        for fila, (t, lar, alz) in enumerate(((0.300, 0.070, 17), (0.325, 0.060, 12), (0.35, 0.050, 8))):
            n = 24
            for j in range(n):
                th = 2 * PI * (j + 0.5 * (fila % 2)) / n
                vent = 0.5 * (1 - math.sin(th))             # el collar se alarga por debajo, como gorguera
                plantar(esp_c, bvh, t, th, mk, lar * kk * (0.8 + 0.5 * vent) * rng.uniform(0.9, 1.1),
                        rad(alz) + rng.uniform(-0.05, 0.05), mt['pluma'], giro=rng.uniform(-0.15, 0.15))
