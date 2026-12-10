"""ES-0032 · diseñador «a» · parámetros de los dos conceptos, poses y materiales.

Concepto 1 «Naturalista escultórico»: proporciones de colibrí real, diez rectrices en abanico.
Concepto 2 «Joya nocturna»: cuerpo negro aterciopelado, silueta de sílfide de cola larga.
Ninguno lleva tentáculo.
"""
import copy

import criatura_comun as cc

# perfil: t, semiancho, semialto dorsal, semialto ventral (t=0 rabadilla … 1 base del pico)
PERFIL_1 = [
    (0.00, 0.020, 0.018, 0.020), (0.10, 0.046, 0.034, 0.042), (0.25, 0.068, 0.050, 0.066),
    (0.42, 0.079, 0.058, 0.092), (0.55, 0.075, 0.056, 0.086), (0.66, 0.057, 0.047, 0.060),
    (0.74, 0.047, 0.043, 0.045), (0.84, 0.056, 0.057, 0.049), (0.90, 0.058, 0.060, 0.048),
    (0.95, 0.044, 0.045, 0.038), (0.985, 0.022, 0.022, 0.020), (1.00, 0.0095, 0.0085, 0.009),
]
# sílfide: más fina, cabeza pequeña, pecho menos hondo
PERFIL_2 = [(t, w * (0.86 if t < 0.7 else 0.9), a * (0.9 if t < 0.7 else 0.9), b * (0.84 if t < 0.7 else 0.9))
            for t, w, a, b in PERFIL_1]


def c1_base():
    return dict(
        concepto=1, cabeceo=45, cuello=1.0, ang_cuello=68, ang_cabeza=26, ang_pico=2,
        perfil=PERFIL_1, quilla=0.38,
        pico_L=0.205, pico_dec=0.035, pico_r=0.0082,
        ojo_t=0.925, ojo_th=0.42, ojo_r=0.0115,
        tam_t=[0, 0.3, 0.5, 0.66, 0.76, 0.9, 1.0], tam_v=[0.066, 0.056, 0.048, 0.031, 0.022, 0.016, 0.008],
        gorguera=(0.70, 0.965, 0.40), corona=None,
        escama=dict(L=1.3, W=0.95, comba=0.15, grosor=0.16, incl=17),
        hombro_t=0.60, hombro_th=0.36, ala_k=1.0, hoz=0.11,
        alas=[dict(e=35, b=-15, p=15, arco=0.08, torsion=10, de=5)],
        cola_L=[0.270, 0.275, 0.280, 0.285, 0.278], cola_W=[0.054] * 5, cola_abanico=50, cola_cabeceo=15,
        cola_forma=lambda m: dict(pp=7, q=0.5),
    )


def c1():
    """Colibrí natural (objetivo artístico del 2026-12-10): la misma anatomía con plumaje más fino,
    ojo con córnea, cuerpo esbelto, pico largo y fino, primarias separadas en abanico y cola larga."""
    p = c1_base()
    p.update(
        cornea=True, densidad=1.55, solape=0.37, ojo_hundido=0.66, borde_liso=True,
        # objetivo artístico: cuerpo esbelto, cabeza pequeña y redonda, pico largo, fino y casi recto,
        # primarias largas y separadas en abanico, cola larga
        pico_r=0.0060, pico_L=0.215, pico_dec=0.012,
        perfil=[(t, w * (0.90 if t < 0.7 else 0.93), a * (0.92 if t < 0.7 else 0.93), b * (0.88 if t < 0.7 else 0.93))
                for t, w, a, b in PERFIL_1[:-1]] + [(1.00, 0.0076, 0.0068, 0.0072)],
        prim=1.06, prim_w=0.78, prim_abanico=0.80, prim_a0=76, hoz=0.09,
        cola_L=[0.300, 0.312, 0.322, 0.330, 0.322], cola_W=[0.056] * 5,
        tam_v=[0.066, 0.056, 0.048, 0.030, 0.020, 0.0135, 0.007],
        contorno_p=dict(w=1.05, pp=4.5, comba=0.16, grosor=0.055, incl=7, incl_var=5),
        escama=dict(L=1.2, W=1.0, comba=0.12, grosor=0.12, incl=13),
        gorguera=(0.71, 0.965, 0.38),
    )
    return p


def c2():
    p = c1_base()
    p.update(
        concepto=2, perfil=PERFIL_2, quilla=0.30, cabeceo=48,
        pico_L=0.125, pico_dec=0.0, pico_r=0.0072,
        ojo_r=0.0105,
        gorguera=(0.70, 0.965, 0.36), corona=(0.855, 0.27),
        escama=dict(L=1.35, W=1.0, comba=0.10, grosor=0.18, incl=19),
        ala_k=0.94, hoz=0.13,
        # rectrices del centro al exterior: internas muy cortas, par externo larguísimo
        cola_L=[0.10, 0.13, 0.17, 0.25, 1.05], cola_W=[0.040, 0.040, 0.042, 0.044, 0.050],
        cola_abanico=26, cola_cabeceo=8, cola_curva=0.05, cola_lira=-0.012, cola_tienda=6,
        cola_giro=105,   # las dos largas giran sobre su eje: muestran ancho desde cualquier ángulo
        cola_forma=lambda m: (dict(pp=9, q=0.5, b=0.04, grosor=0.20, ko=1.0, kh=1.0, kg=1.0) if m == 4
                              else dict(pp=4, q=0.55, kh=0.0)),
    )
    return p


def con(p, **kw):
    q = dict(p)
    q.update(kw)
    return q


# ---------------------------------------------------------------- poses (tres estados)

def permanencia(i, n):
    """Opacidad relativa de la copia i de n: el ala «vive» más tiempo en los extremos de la batida."""
    s = abs(2 * i / (n - 1) - 1)
    return 0.30 + 0.70 * s ** 2.5


def fantasmas(e0=-46, e1=56, n=11, b=0.0, p=10.0, arco=0.12, torsion=14):
    """Abanico de alas semitransparentes para sugerir el aleteo rápido (batida más vertical: avance)."""
    out = []
    for i in range(n):
        e = e0 + (e1 - e0) * i / (n - 1)
        out.append(dict(e=e, b=b, p=p + 0.25 * e, arco=arco * (1 if e > 0 else -0.6), torsion=torsion,
                        fantasma=True, alfa=permanencia(i, n)))
    return out


def ocho(n=11, b0=-58, b1=62):
    """Suspensión: batida horizontal hacia delante en copias + un ala sólida invertida atrás
    (la pala gira sobre su eje largo desde el hombro y vuelve del revés)."""
    out = [dict(e=8, b=b0 + (b1 - b0) * i / (n - 1), p=26, arco=0.10, torsion=12, fantasma=True,
                alfa=permanencia(i, n)) for i in range(n)]
    return out + [dict(e=14, b=b0 - 4, p=152, arco=0.10, torsion=-14)]


def pose(p, estado):
    c = p["concepto"]
    if estado == "reposo":
        if c == 1:
            # suspendido a 45°, cabeza nivelada; alas detenidas en lo alto de la batida, asimétricas
            # objetivo artístico: alas alzadas y abiertas por encima del cuerpo, cola abierta hacia abajo
            return con(p, alas=[dict(e=56, b=-14, p=16, arco=0.12, torsion=12, de=-8, db=8)],
                       cola_abanico=72, cola_cabeceo=20)
        # joya cerrada: alas plegadas, erguida, pico algo bajo, cola colgando
        return con(p, cabeceo=62, cuello=0.85, ang_cuello=80, ang_cabeza=18, ang_pico=-8,
                   alas=[dict(e=-70, b=0, p=0, c=-58, pliegue=1.0, comba=0.0, hombro_k=1.16)],
                   cola_abanico=9, cola_cabeceo=14, cola_curva=0.02, cola_onda=0.012)
    if estado == "extendido":   # para las vistas frontal y dorsal de la hoja de personaje
        return con(p, alas=[dict(e=7, b=3, p=8, arco=0.07, torsion=8)], cola_abanico=64, cola_cabeceo=12)
    if estado == "plano":       # dorsal: cuerpo tendido para ver el dorso entero
        return con(p, cabeceo=10, cuello=1.2, ang_cuello=14, ang_cabeza=6, ang_pico=0,
                   alas=[dict(e=4, b=3, p=4, arco=0.05, torsion=6)], cola_abanico=62, cola_cabeceo=0)
    if estado == "despegue":
        if c == 1:
            return con(p, cabeceo=60, cuello=1.5, ang_cuello=66, ang_cabeza=40, ang_pico=20,
                       alas=[dict(e=64, b=6, p=8, arco=0.20, torsion=18, de=4)],
                       cola_abanico=128, cola_cabeceo=34)
        return con(p, cabeceo=56, cuello=1.45, ang_cuello=64, ang_cabeza=34, ang_pico=14,
                   alas=[dict(e=70, b=-8, p=6, arco=0.22, torsion=18)],
                   cola_abanico=64, cola_cabeceo=30, cola_curva=0.10, cola_lira=0.03)
    if estado == "desplazamiento":
        al = fantasmas(b=-6)
        if c == 1:
            return con(p, cabeceo=16, cuello=1.35, ang_cuello=20, ang_cabeza=8, ang_pico=0,
                       alas=al, cola_abanico=16, cola_cabeceo=2)
        return con(p, cabeceo=12, cuello=1.3, ang_cuello=16, ang_cabeza=6, ang_pico=-2,
                   alas=al, cola_abanico=7, cola_cabeceo=-2, cola_curva=-0.01, cola_onda=0.06)
    raise ValueError(estado)


# ---------------------------------------------------------------- materiales

MATERIALES = ["laca", "cristal", "optico", "satinado"]
ROTULO_MAT = {"laca": "Laca azul tinta (ref. sobria)", "cristal": "Cristal contenido (profundidad)",
              "optico": "Plumaje óptico (iridiscencia tenue)", "satinado": "Satinado técnico (uso web)"}
# paleta: cobalto y ultramar profundo, reflejo cian en garganta, puntas violeta
COBALTO, ULTRAMAR, TINTA, CIAN, VIOLETA = ((0.012, 0.085, 0.50), (0.014, 0.035, 0.26), (0.004, 0.008, 0.035),
                                           (0.02, 0.36, 0.80), (0.20, 0.09, 0.40))


def mats_natural(variante="optico"):
    """Cuatro materiales sobre el mismo modelo y el mismo sombreador de pluma (una lámina por pluma).
    Ninguno emite: todo el color es reflejo o transmisión de la luz de la escena."""
    v = variante
    dorso = [(0.0, COBALTO), (0.34, ULTRAMAR), (0.72, (0.008, 0.014, 0.09)), (1.0, (0.003, 0.004, 0.02))]
    vuelo_r = [(0.0, (0.020, 0.060, 0.34)), (0.5, ULTRAMAR), (1.0, TINTA)]
    garganta = [(0.0, CIAN), (0.34, (0.02, 0.10, 0.70)), (0.70, (0.06, 0.02, 0.34)), (1.0, (0.004, 0.0, 0.02))]
    vientre = (0.020, 0.045, 0.21)
    com = dict(base_osc=0.30, var=0.45)
    if v == "optico":      # barbas en relieve, borde deshilachado, iridiscencia tenue rota pluma a pluma
        cont = dict(barbas=30, sesgo=4.0, relieve=0.22, deshilado=0.70, metal=0.60, rugosidad=0.38)
        vue = dict(barbas=95, sesgo=7.0, relieve=0.35, deshilado=0.88, metal=0.45, rugosidad=0.36,
                   translucido=0.30, col_trans=(0.30, 0.16, 0.50))
        gor = dict(rugosidad=0.30)
    elif v == "laca":      # pieza pulida: sin barbas ni deshilachado, capa de laca, poco cambio con el ángulo
        dorso = [(0.0, (0.010, 0.045, 0.30)), (0.6, (0.007, 0.022, 0.15)), (1.0, TINTA)]
        vuelo_r = [(0.0, (0.010, 0.035, 0.22)), (1.0, TINTA)]
        lk = {"Coat Weight": 1.0, "Coat Roughness": 0.06, "Sheen Weight": 0.0}
        cont = dict(barbas=30, relieve=0.0, deshilado=3.0, metal=0.55, rugosidad=0.30, extra=lk, azar_angulo=0.1)
        vue = dict(barbas=95, relieve=0.0, deshilado=3.0, metal=0.55, rugosidad=0.26, extra=lk, azar_angulo=0.1)
        gor = dict(rugosidad=0.20, capa=1.0)
    elif v == "cristal":   # vidrio tintado poco transparente: la luz entra y tiñe, el fondo apenas se ve
        ck = {"Transmission Weight": 0.62, "IOR": 1.46, "Coat Weight": 1.0, "Coat Roughness": 0.04,
              "Sheen Weight": 0.0}
        cont = dict(barbas=30, relieve=0.0, deshilado=3.0, metal=0.0, rugosidad=0.14, extra=ck, azar_angulo=0.1)
        vue = dict(barbas=95, relieve=0.0, deshilado=3.0, metal=0.0, rugosidad=0.10, extra=ck, azar_angulo=0.1)
        gor = dict(rugosidad=0.12, metal=0.35, capa=1.0)
        com = dict(base_osc=0.45, var=0.5)
    elif v == "satinado":  # lo que un material físico de navegador puede dar: color + rugosidad + sheen
        dorso = [(0.0, (0.012, 0.070, 0.42)), (1.0, (0.008, 0.030, 0.20))]
        vuelo_r = [(0.0, (0.014, 0.045, 0.28)), (1.0, (0.010, 0.025, 0.16))]
        sk = {"Sheen Weight": 0.6, "Sheen Roughness": 0.35, "Sheen Tint": (0.25, 0.45, 1.0, 1)}
        cont = dict(barbas=30, relieve=0.0, deshilado=3.0, metal=0.30, rugosidad=0.48, extra=sk, azar_angulo=0.0)
        vue = dict(barbas=95, relieve=0.0, deshilado=3.0, metal=0.30, rugosidad=0.45, extra=sk, azar_angulo=0.0)
        gor = dict(rugosidad=0.34, metal=0.8)
    else:
        raise ValueError(v)
    m = {}
    # la piel bajo el plumaje va en ultramar oscuro: un hueco entre plumas no debe leerse como agujero negro
    m["cuerpo"] = cc.mat_simple("piel", **{"Base Color": (0.010, 0.022, 0.12, 1), "Roughness": 0.6,
                                           "Specular IOR Level": 0.2})
    m["contorno"] = cc.mat_pluma_nat("contorno", dorso, vientre, **cont, **com, z0=0.60, z1=0.92)
    m["coberteras"] = cc.mat_pluma_nat("coberteras", dorso, vientre, **cont, **com, z0=5, z1=6)
    vcom = dict(raquis=(0.012, 0.012, 0.02), base_osc=0.55, var=0.35, punta=(VIOLETA, 0.66), z0=5, z1=6)
    m["vuelo"] = cc.mat_pluma_nat("vuelo", vuelo_r, vientre, **vue, **vcom)
    m["vuelo_f"] = cc.mat_pluma_nat("vuelo-f", vuelo_r, vientre, alfa=0.2, **vue, **vcom)
    m["coberteras_f"] = cc.mat_pluma_nat("cob-f", dorso, vientre, alfa=0.2, **cont, **com, z0=5, z1=6)
    # garganta y mejilla: cian de frente, cobalto y violeta al sesgo, negra rasante
    m["gorguera"] = cc.mat_optico("gorguera", garganta, **gor)
    m["corona"] = m["gorguera"]
    m["pico"] = cc.mat_simple("pico", **{"Base Color": (0.010, 0.009, 0.010, 1), "Roughness": 0.30,
                                         "Coat Weight": 0.4, "Coat Roughness": 0.15})
    m["ojo"] = cc.mat_simple("iris", **{"Base Color": (0.012, 0.007, 0.004, 1), "Roughness": 0.35})
    m["cornea"] = cc.mat_simple("cornea", **{"Base Color": (1, 1, 1, 1), "Roughness": 0.0, "IOR": 1.376,
                                             "Transmission Weight": 1.0})
    return m


def mats_final(c):
    m = {}
    if c == 1:
        return mats_natural()
    if c == 11:   # primera pasada del concepto 1 («laca y vidrio»), conservada como aprendizaje
        # dorso azul profundo; vientre gris azulado claro: el valor dibuja el volumen, no la saturación
        azul_d, azul_v = (0.008, 0.040, 0.24), (0.22, 0.27, 0.36)
        laca = {"Metallic": 0.7, "Roughness": 0.30, "Coat Weight": 1.0, "Coat Roughness": 0.07}
        vidrio = {"Transmission Weight": 0.75, "Roughness": 0.14, "IOR": 1.45, "Coat Weight": 1.0,
                  "Coat Roughness": 0.05}
        m["cuerpo"] = cc.mat_simple("piel", **{"Base Color": (0.002, 0.003, 0.006, 1), "Roughness": 0.7,
                                               "Specular IOR Level": 0.1})
        m["contorno"] = cc.mat_pluma("laca-contorno", azul_d, azul_v, base_osc=0.25, var=0.5, **laca)
        m["coberteras"] = cc.mat_pluma("laca-coberteras", azul_d, azul_d, base_osc=0.3, var=0.5, **laca)
        # vidrio ahumado: base de cada pluma más oscura que la punta, variación entre plumas
        m["vuelo"] = cc.mat_pluma("vidrio-vuelo", (0.05, 0.13, 0.42), (0.05, 0.13, 0.42), base_osc=0.22, var=0.7,
                                  **vidrio)
        m["gorguera"] = cc.mat_optico("gorguera", [(0.0, (0.03, 0.34, 1.0)), (0.40, (0.01, 0.10, 0.75)),
                                                   (0.78, (0.10, 0.02, 0.42)), (1.0, (0.01, 0.0, 0.06))],
                                      rugosidad=0.24)
        m["corona"] = m["gorguera"]
        m["vuelo_f"] = cc.mat_pluma("vuelo-f", (0.05, 0.13, 0.42), (0.05, 0.13, 0.42), alfa=0.17, **vidrio)
        m["coberteras_f"] = cc.mat_pluma("cob-f", azul_d, azul_d, alfa=0.17, **laca)
    else:
        negro = (0.0045, 0.005, 0.008)
        terc = {"Roughness": 0.9, "Sheen Weight": 0.55, "Sheen Roughness": 0.30, "Sheen Tint": (0.18, 0.30, 0.8, 1),
                "Specular IOR Level": 0.15}
        m["cuerpo"] = cc.mat_simple("piel", **{"Base Color": (0.002, 0.002, 0.003, 1), "Roughness": 0.9})
        m["contorno"] = cc.mat_pluma("terciopelo", negro, negro, base_osc=0.5, var=0.5, **terc)
        m["coberteras"] = m["contorno"]
        # plumas de vuelo: satén negro; un punto más de brillo que el cuerpo para que el borde las dibuje
        m["vuelo"] = cc.mat_pluma("saten-vuelo", negro, negro, base_osc=0.7, var=0.3,
                                  **{"Roughness": 0.36, "Specular IOR Level": 0.35, "Sheen Weight": 0.25,
                                     "Sheen Roughness": 0.3, "Sheen Tint": (0.18, 0.30, 0.8, 1)})
        m["gorguera"] = cc.mat_optico("escama-optica", [(0.0, (0.02, 0.30, 1.0)), (0.30, (0.01, 0.07, 0.62)),
                                                        (0.62, (0.05, 0.01, 0.22)), (1.0, (0.0, 0.0, 0.0))],
                                      rugosidad=0.13)
        m["corona"] = m["gorguera"]
        m["vuelo_f"] = cc.mat_pluma("vuelo-f", negro, negro, alfa=0.30,
                                    **{"Roughness": 0.36, "Specular IOR Level": 0.35, "Sheen Weight": 0.25,
                                       "Sheen Roughness": 0.3, "Sheen Tint": (0.18, 0.30, 0.8, 1)})
        m["coberteras_f"] = m["vuelo_f"]
    m["pico"] = cc.mat_simple("pico", **{"Base Color": (0.006, 0.006, 0.008, 1), "Roughness": 0.32})
    m["ojo"] = cc.mat_simple("ojo", **{"Base Color": (0.002, 0.002, 0.002, 1), "Roughness": 0.04,
                                       "Coat Weight": 1.0, "Coat Roughness": 0.02})
    return m


BASE = {1: c1, 2: c2}
NOMBRE = {1: "Naturalista escultórico", 2: "Joya nocturna"}
__all__ = ["c1", "c2", "con", "pose", "mats_final", "BASE", "NOMBRE", "copy"]
