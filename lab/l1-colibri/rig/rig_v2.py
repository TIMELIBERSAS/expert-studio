# Rig del colibrí sobre la malla V2 (ES-0023, segunda parte): lo que cambia respecto a rig_comun.py.
# En la V2 el cuerpo es una sola piel que se bifurca (tentáculo por el vientre, cola por el lomo), las ventosas
# son conchas dentro de la malla «cuerpo» y las alas traen un pivote (vacío) y un manguito plegado bajo la piel.
# Mismos nombres de hueso que en la V1.
import numpy as np
import bpy
from mathutils.kdtree import KDTree

import rig_comun as C

CONFIG = dict(C.CONFIG,
              eje_aleteo=(1.0, 0.0, 0.0),    # el aleteo gira alrededor del eje +X del pivote (TRASPASO de ES-0019)
              manguito=0.045,                # 18 u: a menos de esto de la piel, el ala se queda en parte con el cuerpo
              radio_manguito=0.08,           # más allá del radio enterrado + esto (desde el pivote) no hay manguito
              suavizado_manguito=0,          # vueltas de suavizado del peso del manguito (probado con 3: peor)
              # fracciones del tramo horquilla-pico leídas de la línea media de la V2 (tabla «puntos» del JSON):
              # el cuello va de la altura de la garganta (0,45) a la base de la cabeza (0,55)
              f_medio=0.20, f_cuello=0.45, f_cabeza=0.55,
              mezcla_cuello_v2=1.0,          # semiancho de mezcla en cada extremo del cuello, en largos de cuello
              raiz_cola=0.10,                # fracción de la cola que se mezcla con la columna
              f_horquilla=0.97)              # la base del tentáculo, como fracción de su rama hasta la horquilla


def raices(n, E):
    """Componentes conexas de un grafo de n vértices: devuelve, por vértice, el representante de su componente."""
    padre = list(range(n))

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    for a, b in E.tolist():
        ra, rb = raiz(a), raiz(b)
        if ra != rb:
            padre[ra] = rb
    return np.array([raiz(i) for i in range(n)])


def analizar(piezas, cfg=CONFIG):
    """Como rig_comun.analizar, para una piel que se bifurca. Añade: piel, es_cola, m_ala_* (manguito)."""
    G = dict(cfg=cfg, v2=True)
    me = piezas["cuerpo"].data
    V, E = C.coords(me), C.aristas(me)
    cc = sorted(C.conchas(me), key=len, reverse=True)
    piel = np.zeros(len(V), bool)
    piel[cc[0]] = True
    G["piel"], G["conchas"] = piel, cc[1:]
    Ep = E[piel[E[:, 0]] & piel[E[:, 1]]]
    # Tres extremos de la piel: punta del tentáculo (hito de perfil), punta del pico y punta de la cola
    # (el vértice más lejos de los otros dos). La cola es lo que queda en una pieza distinta de la del
    # tentáculo al cortar la piel por distancia geodésica al pico, con el corte más cercano al pico que los separa.
    hito = np.array(cfg["punta_tentaculo"])
    dxz = np.hypot(V[:, 0] - hito[0], V[:, 2] - hito[2])
    dxz[~piel] = np.inf
    it = int(np.argmin(dxz))
    ib = int(np.argmax(np.where(piel, V[:, 0], -np.inf)))
    dt, db = C.geodesica(V, Ep, it), C.geodesica(V, Ep, ib)
    if not np.isfinite(dt[piel]).all():
        raise SystemExit("La piel del cuerpo no es conexa")
    ic = int(np.argmax(np.where(piel, np.minimum(dt, db), -np.inf)))
    dt, db = (np.where(piel, d, 0.0) for d in (dt, db))             # las conchas no cuentan (allí valen infinito)

    def corte(T):
        """Componentes de la piel que queda a más de T del pico: ¿siguen unidos tentáculo y cola?"""
        m = piel & (db > T)
        r = raices(len(V), Ep[m[Ep[:, 0]] & m[Ep[:, 1]]])
        return r[it] == r[ic], r

    T0, T1 = 0.0, min(db[it], db[ic]) - 1e-6                        # con T0 están unidos; con T1, separados
    for _ in range(16):
        Tm = (T0 + T1) / 2
        if corte(Tm)[0]:
            T0 = Tm
        else:
            T1 = Tm
    r = corte(T1)[1]
    es_cola = piel & (db > T1) & (r == r[ic])
    es_tent = piel & (db > T1) & (r == r[it])
    tronco = piel & ~es_cola
    c, dm, s = C.linea_media(V[tronco], dt[tronco], plano=False)
    sv = np.zeros(len(V))
    sv[piel] = np.interp(dt[piel], dm, s)
    fino = np.linspace(0, s[-1], 2000)
    pf = np.array([C.punto(c, s, x) for x in fino])
    sT = float(fino[np.argmin(np.linalg.norm(pf - np.array(cfg["base_tentaculo"]), axis=1))])
    # El hito de la V1 cae dentro del tronco de la V2: la cadena del tentáculo empieza justo bajo la horquilla,
    # para que el primer hueso no arrastre la raíz de la cola.
    borde = es_tent & (db < T1 + 0.02)
    s_horquilla = float(np.median(sv[borde])) if borde.any() else float(sv[es_tent].max())
    sT = min(sT, cfg["f_horquilla"] * s_horquilla)
    Lc = s[-1] - sT
    sM, sN, sH = sT + cfg["f_medio"] * Lc, sT + cfg["f_cuello"] * Lc, sT + cfg["f_cabeza"] * Lc
    n, r = cfg["n_tentaculo"], cfg["afinado_tentaculo"]
    lon = np.array([r ** i for i in range(n)])
    lon = lon / lon.sum() * sT
    st = sT - np.r_[0.0, np.cumsum(lon)]
    st[-1] = 0.0
    # Parámetro de la cola: 0 justo en el corte (así la mezcla de la raíz no da saltos entre vecinos), 1 en la punta.
    q = np.where(es_cola, (db - T1) / (db[es_cola].max() - T1), 0.0)
    G["entra_cola"] = q
    # Las conchas (aros de ventosa) heredan los parámetros del vértice de piel más cercano a su centro
    arbol = KDTree(int(piel.sum()))
    ip = np.nonzero(piel)[0]
    for k, i in enumerate(ip.tolist()):
        arbol.insert(V[i], k)
    arbol.balance()
    G["kd_piel"], G["ip"] = arbol, ip
    G["piel_de_concha"] = []
    for ix in G["conchas"]:
        j = int(ip[arbol.find(V[ix].mean(0))[1]])
        G["piel_de_concha"].append(j)
        sv[ix] = sv[j]
    G["linea_tabla"] = {"%.2f" % f: [round(float(x), 3) for x in C.punto(c, s, sT + f * Lc)] for f in np.arange(0, 1.01, 0.05)}
    G.update(s_cuerpo=sv, linea=c, linea_s=s, sT=sT, sM=sM, sN=sN, sH=sH, s_pico=float(s[-1]), s_tent=st,
             es_cola=es_cola, q_cola=q,
             horquilla=dict(corte_a_distancia_del_pico=round(float(T1), 4), s_horquilla=round(s_horquilla, 4),
                            vertices_cola=int(es_cola.sum()), vertices_tentaculo=int(es_tent.sum()),
                            vertices_piel=int(piel.sum()), conchas=len(cc) - 1))
    P = lambda x: C.punto(c, s, x)
    H = []
    N = P(sN)
    H.append(("raiz", N, N + np.array([0, 0, 0.06]), None, False, False))
    H.append(("columna_01", N, P(sM), "raiz", False, True))
    H.append(("columna_02", P(sM), P(sT), "columna_01", True, True))
    H.append(("cuello", N, P(sH), "columna_01", False, True))
    H.append(("cabeza", P(sH), P(s[-1]), "cuello", True, True))
    # Alas: del pivote a la punta. La dirección se toma del ala izquierda y se refleja, para que el batido sea simétrico.
    cuerpo_bvh = C.bvh(V, C.caras_de(piezas["cuerpo"]))
    Wi = C.coords(piezas["ala_izq"].data)
    pi = np.array(bpy.data.objects["pivote_ala_izq"].matrix_world.translation)
    d0 = Wi[int(np.argmax(np.linalg.norm(Wi - pi, axis=1)))] - pi
    L = float(np.linalg.norm(d0))
    d0 /= L
    G["pivotes"] = {}
    for lado, nom in ((1, "ala_izq"), (-1, "ala_der")):
        W = C.coords(piezas[nom].data)
        piv = np.array(bpy.data.objects["pivote_" + nom].matrix_world.translation)
        d = d0 * np.array([1, lado, 1])
        u = ((W - piv) @ d) / L
        dist = np.abs(C.distancia_firmada(cuerpo_bvh, W))
        ins = C.dentro(cuerpo_bvh, W)
        # Manguito: 1 en lo enterrado, baja con la distancia a la piel y se corta lejos del pivote (las plumas
        # traseras pasan cerca del lomo y no son manguito). Se suaviza sobre la malla para que no queden picos.
        rp = np.linalg.norm(W - piv, axis=1)
        r0 = float(rp[ins].max()) if ins.any() else 0.0
        m = np.where(ins, 1.0, 1 - C.suave(dist / cfg["manguito"])) * (1 - C.suave((rp - r0) / cfg["radio_manguito"]))
        Ea = C.aristas(piezas[nom].data)
        for _ in range(cfg["suavizado_manguito"]):
            suma, cuenta = np.zeros(len(W)), np.zeros(len(W))
            np.add.at(suma, Ea[:, 0], m[Ea[:, 1]])
            np.add.at(suma, Ea[:, 1], m[Ea[:, 0]])
            np.add.at(cuenta, Ea[:, 0], 1)
            np.add.at(cuenta, Ea[:, 1], 1)
            m = np.where(ins, 1.0, 0.5 * m + 0.5 * suma / np.maximum(cuenta, 1))
        m = np.where(m < 0.02, 0.0, m)
        G["u_" + nom], G["m_" + nom], G["dentro_" + nom] = u, m, ins
        G["radio_enterrado_" + nom] = round(r0, 4)
        G["pivotes"][nom] = [round(float(x), 4) for x in piv]
        ant = "columna_01"
        J = [piv + d * uk * L for uk in cfg["u_ala"]]
        for k, hn in enumerate(("hombro", "01", "02")):
            H.append(("%s_%s" % (nom, hn), J[k], J[k + 1], ant, k > 0, True))
            ant = "%s_%s" % (nom, hn)
    # Cola: dos huesos por los centroides de la rama (las dos plumas van juntas)
    J = []
    for qk in cfg["q_cola"]:
        mk = es_cola & (np.abs(q - qk) < 0.06)
        J.append(V[mk].mean(0))
    # La cola cuelga del hueso de columna que domina en su raíz (en la V2 sale del lomo, por encima de la cintura)
    padre_cola = "columna_01" if float(np.median(sv[es_cola & (q < 0.06)])) > sM else "columna_02"
    H.append(("cola_01", J[0], J[1], padre_cola, False, True))
    H.append(("cola_02", J[1], J[2], "cola_01", True, True))
    ant = "columna_02"
    G["tent"] = []
    for i in range(n):
        nom = "tentaculo_%02d" % (i + 1)
        H.append((nom, P(st[i]), P(st[i + 1]), ant, True, True))
        G["tent"].append(nom)
        ant = nom
    G["huesos"] = H
    G["nombres"] = [h[0] for h in H]
    return G


def pesos(G, piezas, W_auto=None):
    """Pesos por código para la V2: cadena sobre la línea media, cola por su rama, conchas rígidas y
    alas por envergadura con el manguito pegado al cuerpo."""
    nom = G["nombres"]
    col = {n: i for i, n in enumerate(nom)}
    cfg = G["cfg"]
    a = cfg["ancho_mezcla"]
    out = {}
    cadena = list(reversed(G["tent"])) + ["columna_02", "columna_01"]
    nodos = list(G["s_tent"][::-1]) + [G["sM"], G["s_pico"]]
    es_cola, q = G["es_cola"], G["q_cola"]
    # La cola no se trata aparte en la cadena: en su raíz tiene el mismo peso de columna que el lomo del que
    # sale (así no hay saltos entre vecinos) y más allá manda la mezcla hacia sus dos huesos.
    s = G["s_cuerpo"]
    Wc = C.pesos_cadena(s, nodos, a)
    W = np.zeros((len(Wc), len(nom)))
    for k, n in enumerate(cadena):
        W[:, col[n]] = Wc[:, k]
    # Cuello y cabeza: el ave va encorvada y los hombros quedan a la altura de la nuca, así que la distancia a lo
    # largo del cuerpo no separa nuca de lomo. Se reparte por planos perpendiculares al hueso del cuello.
    Vc = C.coords(piezas["cuerpo"].data)
    hN, hH = (np.array(next(h[1] for h in G["huesos"] if h[0] == n)) for n in ("cuello", "cabeza"))
    largo = float(np.linalg.norm(hH - hN))
    p = (Vc - hN) @ ((hH - hN) / largo)
    Wp = C.pesos_cadena(np.clip(p, -1.0, 1.0), [-1.0, 0.0, largo, 1.0],
                        [0, cfg["mezcla_cuello_v2"], cfg["mezcla_cuello_v2"], 0])
    tronco = W[:, col["columna_01"]].copy()
    for k, n in enumerate(("columna_01", "cuello", "cabeza")):
        W[:, col[n]] = tronco * Wp[:, k]
    G["cuello_automatico"] = False      # en la V2 el cuello va por código, sin pesos de calor
    r = (C.suave(G["entra_cola"] / cfg["raiz_cola"]) * es_cola)[:, None]
    Wq = C.pesos_cadena(q, cfg["q_cola"], a)
    Wk = np.zeros_like(W)
    Wk[:, col["cola_01"]], Wk[:, col["cola_02"]] = Wq[:, 0], Wq[:, 1]
    W = (1 - r) * W + r * Wk
    for ix, j in zip(G["conchas"], G["piel_de_concha"]):
        W[ix] = W[j]
    out["cuerpo"] = C.limitar(W)
    ip, kd = G["ip"], G["kd_piel"]
    for ala in ("ala_izq", "ala_der"):
        Va = C.coords(piezas[ala].data)
        Wc = C.pesos_cadena(np.clip(G["u_" + ala], 0, 1), cfg["u_ala"], a)
        W = np.zeros((len(Wc), len(nom)))
        for k, hn in enumerate(("hombro", "01", "02")):
            W[:, col["%s_%s" % (ala, hn)]] = Wc[:, k]
        m = G["m_" + ala]
        for i in np.nonzero(m > 0)[0].tolist():
            W[i] = (1 - m[i]) * W[i] + m[i] * out["cuerpo"][int(ip[kd.find(Va[i])[1]])]
        out[ala] = C.limitar(W)
    return out
