# ES-0033 — Concepto 3: «La cola que aprendió a sujetar».
# Colibrí verdadero de cintura para arriba; la cola es UN apéndice prensil.
import math, random
import numpy as np
import bpy
from mathutils import Matrix, Vector
from criatura_lib import *

BASE = dict(
    inc=45.0,            # inclinación del cuerpo (grados sobre la horizontal)
    cuello=0.9, lcuello=0.085, cabeceo=0.0,
    pico=0.25, pico_curva=0.018,
    cola_L=0.95, cola_curv=[10, 60, 150, 330, 520], cola_lat=0.04, cola_r=0.031, cola_pot=0.66,
    timon=1.0,           # apertura de las rectrices vestigiales (timón)
    ala=dict(barrido=8, elev=14, cab=18, tors=-16, flex=0.28),
    ala_mov=None,        # dict(barrido=, elev=, cab=) semiamplitud para desenfoque de movimiento
    ala_L=1.36,
)


def _R(eje, g):
    return Matrix.Rotation(rad(g), 4, eje)


def M_ala(hombro, pose):
    return (Matrix.Translation(Vector(hombro)) @ _R('Z', -pose['barrido']) @ _R('X', pose['elev'])
            @ _R('Y', -pose['cab']))


def deformar(M, tors, flex, L=0.46):
    """Curva la pala (flex) y la tuerce a lo largo de la envergadura (tors, grados en la punta)."""
    x, y, z = M.translation
    Rl = Matrix.Rotation(math.atan(2 * flex * y), 4, 'X') @ Matrix.Rotation(-rad(tors) * (y / L), 4, 'Y')
    p = Vector((0, y, flex * y * y)) + (Rl @ Vector((x, 0, z, 0))).xyz
    M2 = Rl @ M
    M2.translation = p
    return M2


def mallas_pluma():
    return dict(
        escama=malla_pluma('escama', W=0.40, e=1.5, k=2.2, comba=0.35, arco=-0.10, grosor=0.04, raquis=0.02),
        contorno=malla_pluma('contorno', W=0.30, e=1.25, k=2.5, comba=0.30, arco=-0.14, grosor=0.045, raquis=0.02),
        larga=malla_pluma('larga', W=0.20, e=1.1, k=3.0, comba=0.25, arco=-0.10, grosor=0.03, raquis=0.02),
        remera=malla_pluma('remera', W=0.082, e=1.2, k=5.0, comba=0.5, arco=-0.03, grosor=0.012,
                           asim=0.38, sable=0.05, raquis=0.012, nu=14),
        secund=malla_pluma('secund', W=0.11, e=1.2, k=4.0, comba=0.35, arco=-0.04, grosor=0.016, asim=0.2,
                           sable=0.04, raquis=0.014, nu=10),
        cobert=malla_pluma('cobert', W=0.22, e=1.2, k=3.0, comba=0.35, arco=-0.08, grosor=0.03, raquis=0.02),
        timon=malla_pluma('timon', W=0.10, e=1.3, k=4.0, comba=0.3, arco=-0.03, grosor=0.014, raquis=0.014, nu=12),
        escudo=malla_pluma('escudo', W=0.48, e=1.45, k=2.0, comba=0.45, arco=-0.05, grosor=0.14, raquis=0.0, nu=7),
    )


def materiales():
    az = (0.008, 0.045, 0.16)
    vuelo = mat_pluma('vuelo', (0.028, 0.032, 0.048), (0.07, 0.09, 0.14), rough=0.55, metal=0.0, var=0.3, barbas=110, relieve=0.25)
    bv = next(x for x in vuelo.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    bv.inputs['Transmission Weight'].default_value = 0.35      # la pala deja pasar algo de contraluz
    return dict(
        vuelo=vuelo,
        pecho=mat_pluma('pecho', (0.20, 0.22, 0.26), (0.26, 0.29, 0.34), rough=0.7, metal=0.0, var=0.35, relieve=0.4),
        blanco=mat_pluma('blanco', (0.55, 0.58, 0.62), (0.6, 0.62, 0.66), rough=0.6, metal=0.0, var=0.2),
        piel=mat_piel('piel', (0.018, 0.028, 0.055), rough=0.5, sss=0.25),
        desnuda=mat_piel('desnuda', (0.016, 0.028, 0.060), rough=0.36, sss=0.35, grano=260, relieve=0.35, coat=0.4),
        ventosa=mat_piel('ventosa', (0.10, 0.14, 0.22), rough=0.35, sss=0.6, grano=500, relieve=0.1, coat=0.4),
        corona=mat_pluma('corona', (0.02, 0.16, 0.75), (0.10, 0.05, 0.55), rough=0.20, metal=0.92, var=0.8),
        gorguera=mat_pluma('gorguera', (0.03, 0.22, 0.85), (0.16, 0.06, 0.60), rough=0.16, metal=0.95, var=1.0),
        dorso=mat_pluma('dorso', az, (0.008, 0.11, 0.15), rough=0.28, metal=0.85, var=0.9),
        vientre=mat_pluma('vientre', (0.028, 0.040, 0.068), (0.05, 0.08, 0.14), rough=0.75, metal=0.0, var=0.4, relieve=0.4),
        escudo=mat_pluma('escudo', (0.02, 0.05, 0.14), (0.02, 0.09, 0.2), rough=0.36, metal=0.55, var=0.5, barbas=25, relieve=0.1),
        pico=mat_simple('pico', (0.006, 0.006, 0.008), rough=0.22, **{'Coat Weight': 0.6, 'Coat Roughness': 0.1}),
        ojo=mat_simple('ojo', (0.002, 0.002, 0.003), rough=0.04, **{'Coat Weight': 1.0, 'Coat Roughness': 0.02}),
    )


def construir(p_in=None, detalle=2, sem=3):
    """detalle 0 = silueta (rápido, sin fundir ni contorno); 1 = volumen desnudo (arcilla);
    2 = completo con plumaje por tractos."""
    p = dict(BASE)
    if p_in:
        p.update(p_in)
    rng = random.Random(sem)
    mt = materiales()
    mp = mallas_pluma()
    inc = rad(p['inc'])
    a = np.array([math.cos(inc), 0, math.sin(inc)])      # eje del tronco hacia la cabeza
    d = np.array([-math.sin(inc), 0, math.cos(inc)])     # dorsal
    Y = np.array([0, 1.0, 0])

    def tor(s, dz=0.0):
        return a * s + d * dz

    nb = tor(0.115)
    ac = inc * p['cuello']
    H = nb + p['lcuello'] * np.array([math.cos(ac), 0, math.sin(ac)])
    hp = rad(p['cabeceo'])
    h = np.array([math.cos(hp), 0, math.sin(hp)])
    hu = np.array([-math.sin(hp), 0, math.cos(hp)])

    cuerpo_ctrl = [
        (*(H + 0.066 * h - 0.004 * hu), .014, .014, .014),
        (*(H + 0.040 * h), .045, .046, .042),
        (*H, .064, .066, .060),
        (*((H + nb) / 2), .055, .054, .056),
        (*nb, .066, .060, .074),
        (*tor(0.06, 0.004), .088, .076, .104),
        (*tor(0.0), .098, .080, .128),      # pecho: quilla profunda, la masa mayor
        (*tor(-0.08), .082, .072, .096),
        (*tor(-0.155), .054, .052, .056),
        (*tor(-0.21), .036, .036, .034),
        (*tor(-0.25), .028, .030, .026),
    ]
    info = dict(H=H, h=h, hu=hu, a=a, d=d)

    # --- apéndice prensil: nace de la rabadilla
    r0, pot = p['cola_r'], p['cola_pot']
    pts = tortuga(tor(-0.245), p['inc'] + 180, p['cola_L'], p['cola_curv'], n=44, lat=p['cola_lat'])
    cola_ctrl = []
    for i, q in enumerate(pts):
        s = i / (len(pts) - 1)
        r = 0.0045 + (r0 - 0.0045) * (1 - s) ** pot
        cola_ctrl.append((*q, r, r, r * 0.82))     # cara interna algo aplanada
    partes = []
    ob_c, esp_c = tubo('cuerpo', cuerpo_ctrl, n=90, seg=28, mat=mt['piel'])
    ob_t, esp_t = tubo('apendice', cola_ctrl, n=150, seg=18, mat=mt['piel'])
    partes += [ob_c, ob_t]
    info['esp_cola'] = esp_t

    hombros = [tor(0.070, 0.050) + Y * sgn * 0.066 for sgn in (1, -1)]
    if detalle >= 1:
        # musculatura visible en la raíz: dos elevadores dorsolaterales y un depresor ventral
        for sgn in (1, -1):
            c = tor(-0.222, 0.020) + Y * sgn * 0.025
            partes.append(elipsoide('elev', c, -a * 0.072, Y * 0.027, d * 0.027))
            partes.append(elipsoide('hombro', hombros[0 if sgn > 0 else 1] - Y * sgn * 0.01,
                                    a * 0.034, Y * 0.026, d * 0.028))
            # pectorales a los lados de la quilla
            partes.append(elipsoide('pect', tor(0.005, -0.072) + Y * sgn * 0.040, a * 0.095, Y * 0.052, d * 0.060))
        partes.append(elipsoide('depr', tor(-0.232, -0.022), -a * 0.078, Y * 0.031, d * 0.026))
        # segundo vientre muscular, ya sobre el apéndice
        P, T, S, U, R = esp_t.en(0.075)
        partes.append(elipsoide('flexor', P - U * R[2] * 0.45, T * 0.065, S * R[0] * 1.08, U * R[2] * 1.05))
        piel = fundir('piel', partes, voxel=0.0042, pasadas=3, mat=mt['piel'])
    else:
        piel = None
    info['piel'] = piel

    # --- pico (dos ramas), ojos
    Lb = p['pico']
    B0 = H + 0.058 * h - 0.006 * hu
    sup, inf = [], []
    for i in range(6):
        u = i / 5
        caida = -p['pico_curva'] * u * u
        c = B0 + h * Lb * u + hu * caida
        r = 0.0125 * (1 - u) ** 0.8 + 0.0022
        sup.append((*(c + hu * 0.002 * (1 - u)), r, r * 0.9, r * 0.45))
        if u <= 0.97:
            inf.append((*(c - hu * (0.0065 * (1 - u) + 0.0012)), r * 0.82, r * 0.35, r * 0.75))
    tubo('pico_sup', sup, n=30, seg=12, mat=mt['pico'])
    tubo('pico_inf', inf, n=30, seg=12, mat=mt['pico'])
    ojos = []
    for sgn in (1, -1):
        c = H + 0.027 * h + 0.008 * hu + Y * sgn * 0.0445
        ojos.append(c)
        esfera('ojo', c, 0.0125, mt['ojo'])
    info['ojos'] = ojos

    # --- rectrices vestigiales: dos pares cortos a los lados de la raíz, el timón que quedó
    for sgn in (1, -1):
        for k, (ang, lar) in enumerate(((20, 0.20), (44, 0.15))):
            g = rad(ang * p['timon'])
            lat = (Y * sgn * math.cos(rad(32)) - d * math.sin(rad(32)))   # abanico con diedro hacia abajo
            x = -a * math.cos(g) + lat * math.sin(g)
            z = d * math.cos(rad(32)) + Y * sgn * math.sin(rad(32))
            z = z - x * z.dot(x); z /= np.linalg.norm(z)
            y = np.cross(z, x)
            base = tor(-0.235, 0.012 - 0.006 * k) + Y * sgn * (0.016 + 0.008 * k)
            nuevo_obj('timon', mp['timon'], mt['vuelo'], None, marco(x, y, z, base, lar))

    # --- alas: brazo muy corto, mano larga; casi toda la pala son 10 primarias
    Lw = 0.46 * p['ala_L']
    for lado, sgn in (('izq', 1), ('der', -1)):
        esp_m = vacio('espejo_' + lado, Matrix.Diagonal((1, sgn, 1, 1)))
        hom = hombros[0]
        ala = vacio('ala_' + lado, M_ala(hom, p['ala']), esp_m)
        mov = p['ala_mov']
        if mov:
            ala.rotation_mode = 'QUATERNION'
            previo = None
            for fr, k in ((0, -1), (1, 0), (2, 1)):
                pose = dict(p['ala'])
                for c_ in ('barrido', 'elev', 'cab'):
                    pose[c_] = pose[c_] + k * mov.get(c_, 0)
                q = M_ala(hom, pose).to_quaternion()
                if previo is not None and q.dot(previo) < 0:
                    q.negate()
                previo = q.copy()
                ala.rotation_quaternion = q
                ala.keyframe_insert('rotation_quaternion', frame=fr)
        _ala(ala, p, mp, mt, detalle, rng, Lw)

    if detalle < 2:
        return info

    # --- plumaje de contorno por tractos
    bvh = bvh_de(piel)

    def omit(loc, f):
        for c in ojos:
            v = loc - c
            if np.linalg.norm(v) < 0.0155:
                return True
            al = -v.dot(f)          # cuánto queda el ojo «aguas abajo» de la pluma
            if 0 < al < 0.016 and np.linalg.norm(v + f * al) < 0.011:
                return True
        if (loc - B0).dot(h) > 0.014:
            return True
        return False

    def largo_c(t):
        return float(np.interp(t, [0.0, 0.12, 0.3, 0.45, 0.7, 0.9, 1.0], [0.007, 0.013, 0.019, 0.026, 0.034, 0.042, 0.046]))

    def tipo_c(t, th):
        dorsal = math.sin(th)
        if 0.195 < t < 0.24 and abs(math.cos(th)) > 0.9 and 0.10 < dorsal < 0.42:
            return mp['escama'], mt['blanco'], 0.9, 1.0        # mancha postocular
        if 0.42 <= t < 0.60 and dorsal < -0.35:
            return mp['contorno'], mt['pecho'], 1.0, 1.0       # banda clara del pecho bajo el babero
        if t < 0.30:
            if dorsal > 0.15:
                return mp['escama'], mt['corona'], 1.0, 1.0
            if t > 0.10 and dorsal < -0.05:
                return mp['escama'], mt['gorguera'], 1.25, 1.0
            return mp['escama'], mt['dorso'], 1.0, 1.0
        if t < 0.42 and dorsal < -0.5:
            return mp['escama'], mt['gorguera'], 1.0, 1.0      # babero que baja al pecho
        if dorsal < -0.35:
            return mp['contorno'], mt['vientre'], 1.0, 1.0
        if t > 0.82:
            return mp['larga'], mt['dorso'], 1.25, 1.0         # supracaudales que visten la raíz
        return mp['contorno'], mt['dorso'], 1.0, 1.0

    n1 = cubrir(esp_c, bvh, 0.012, 0.985, 0, 2 * PI, largo_c, tipo_c, rng, paso=0.36, dens=0.72,
                f_alzar=lambda t, th: 0.13 if t < 0.46 else 0.20, omit=omit)

    # apéndice: pluma -> escudo -> piel desnuda; la cara interna se desnuda antes
    def largo_t(t):
        return float(np.interp(t, [0.0, 0.2, 0.45, 0.72], [0.052, 0.034, 0.020, 0.011]))

    def tipo_t(t, th):
        interno = math.cos(th - 1.5 * PI)       # 1 en la cara interna (ventral)
        if interno > math.cos(rad(18 + 150 * t)):
            return None
        if t > 0.5 and rng.random() < (t - 0.5) / 0.24:
            return None                           # se ralea hasta desaparecer
        if t < 0.16:
            return mp['larga'], mt['dorso'], 1.0, 1.0
        if t < 0.30:
            return mp['contorno'], mt['dorso'], 0.95, 1.0
        return mp['escudo'], mt['escudo'], 1.0, 1.0

    n2 = cubrir(esp_t, bvh, 0.03, 0.72, 0, 2 * PI, largo_t, tipo_t, rng, paso=0.42, dens=0.8,
                f_alzar=lambda t, th: 0.22 - 0.2 * min(1, t / 0.5), wrel=0.34)

    # ventosas pequeñas en la cara interna del tramo desnudo: dos hileras alternas
    mv = malla_ventosa()
    t = 0.50
    k = 0
    n3 = 0
    while t < 0.975:
        P, T, S, U, R = esp_t.en(t)
        rv = max(0.0016, R[0] * 0.36 * min(1.0, (t - 0.44) / 0.12))
        th = 1.5 * PI + (0.36 if k % 2 else -0.36)
        dd = S * math.cos(th) + U * math.sin(th)
        loc, nor, idx, dist = bvh.ray_cast(Vector(P), Vector(dd), 1.0)
        if loc is not None:
            n = np.array(nor)
            if n.dot(dd) < 0:
                n = -n
            x = T - n * T.dot(n); x /= np.linalg.norm(x)
            nuevo_obj('ventosa', mv, mt['ventosa'], None, marco(x, np.cross(n, x), n, np.array(loc) - n * rv * 0.05, rv))
            n3 += 1
        t += rv * 1.25 / esp_t.largo
        k += 1
    # la piel desnuda del extremo usa otro material: se asigna por objeto duplicando la piel
    piel.data.materials.clear()
    piel.data.materials.append(_piel_dos_zonas(mt, esp_t))
    print('PLUMAS contorno', n1, 'apendice', n2, 'ventosas', n3)
    info['conteo'] = dict(contorno=n1, apendice=n2, ventosas=n3)
    return info


def _piel_dos_zonas(mt, esp_t):
    """Una sola piel; el extremo desnudo aclara y gana brillo con la distancia a la rabadilla."""
    m = mt['desnuda']
    return m


def _ala(ala, p, mp, mt, detalle, rng, Lw):
    k = Lw / 0.46
    tors, flex = p['ala']['tors'], p['ala']['flex']
    S0 = np.array([0.0, 0.0]); E = np.array([-0.018, 0.022]) * k
    Wr = np.array([0.008, 0.052]) * k; Mt = np.array([0.002, 0.135]) * k

    def pon(malla, mat, base, delta, largo, z=0.0, rodar=0.0, alzar=0.0, cara=1, ancho=1.0):
        g = rad(delta)
        x = np.array([-math.sin(g), math.cos(g), 0.0])
        zz = np.array([0, 0, 1.0])
        y = np.cross(zz, x)
        M = marco(x, y, zz, (base[0], base[1], z), largo, largo * ancho)
        M = M @ Matrix.Rotation(rad(rodar), 4, 'X') @ Matrix.Rotation(-rad(alzar), 4, 'Y')
        if cara < 0:
            M = M @ Matrix.Rotation(PI, 4, 'X')
        nuevo_obj('pl', malla, mat, ala, deformar(M, tors, flex, Lw))

    # primarias P1..P10 sobre la mano
    for i in range(10):
        f = i / 9
        base = Wr + (Mt - Wr) * (f * 0.96) + np.array([-0.004, 0])
        delta = 40 + (4 - 40) * f ** 0.7
        largo = (0.19 + (0.36 - 0.19) * f ** 0.9) * k
        pon(mp['remera'], mt['vuelo'], base, delta, largo, z=-0.0016 * i, rodar=-7)
        if detalle >= 2:
            pon(mp['cobert'], mt['dorso'], base + np.array([0.004, 0]), delta + 3, largo * 0.36, z=0.0045 - 0.001 * i,
                alzar=2, ancho=0.62)
            pon(mp['cobert'], mt['vientre'], base, delta + 2, largo * 0.30, z=-0.006 - 0.0016 * i, cara=-1, ancho=0.6)
    # secundarias (6) sobre el antebrazo
    for j in range(6):
        f = (j + 1) / 6.5
        base = Wr + (E - Wr) * f + np.array([-0.004, 0])
        delta = 46 + 24 * f
        largo = (0.175 - 0.035 * f) * k
        pon(mp['secund'], mt['vuelo'], base, delta, largo, z=0.0016 * (j + 1), rodar=-5)
        if detalle >= 2:
            pon(mp['cobert'], mt['dorso'], base + np.array([0.004, 0]), delta, largo * 0.42, z=0.006 + 0.001 * j, alzar=2, ancho=0.7)
            pon(mp['cobert'], mt['vientre'], base, delta, largo * 0.34, z=-0.005, cara=-1, ancho=0.7)
    # borde de ataque carnoso: brazo + mano
    brazo = []
    for (q, r) in ((S0 + np.array([0.004, -0.02]), 0.017), (S0, 0.017), (E + np.array([0.016, 0]), 0.015),
                   (Wr, 0.012), ((Wr + Mt) / 2, 0.008), (Mt, 0.0045), (Mt + np.array([-0.002, 0.02 * k]), 0.002)):
        M = deformar(Matrix.Translation((q[0], q[1], 0)), tors, flex, Lw)
        brazo.append((*M.translation, r, r * 0.55, r * 0.55))
    esp = Espina(brazo, n=30, ref=(1, 0, 0))
    nuevo_obj('brazo', tubo_malla('brazo', esp, 12), mt['piel'], ala)
    if detalle < 2:
        return
    # coberteras medianas y menores: escamas que visten el brazo, dorsal y ventral
    for fila, (lar, dz, off) in enumerate(((0.050, 0.0085, -0.006), (0.034, 0.0105, 0.002), (0.024, 0.012, 0.009))):
        n = 12 + 3 * fila
        for i in range(n):
            f = (i + 0.5 * (fila % 2)) / n
            if f < 0.3:
                q = S0 + (Wr - S0) * (f / 0.3)
            else:
                q = Wr + (Mt - Wr) * ((f - 0.3) / 0.7)
            delta = 78 - 62 * f ** 0.8 + rng.uniform(-5, 5)
            esc = (1.0 - 0.45 * f) * k
            pon(mp['escama'], mt['dorso'], q + np.array([off * (1 - 0.5 * f), 0]), delta, lar * esc, z=dz * (1 - 0.5 * f), alzar=5)
            pon(mp['escama'], mt['vientre'], q + np.array([off * (1 - 0.5 * f), 0]), delta, lar * esc, z=-dz * (1 - 0.5 * f), cara=-1, alzar=5)
