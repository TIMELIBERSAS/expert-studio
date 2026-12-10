// Trayectoria del colibrí y de la cámara, por formato. Todo es función del avance p (0…1): no hay
// estado ni tiempo aquí, así que cualquier punto del recorrido aguanta parado y al revés.
// Convención: rumbo ψ → frente = (cos ψ, 0, sin ψ), derecha = (−sin ψ, 0, cos ψ).
// Ángulo de cámara θ (grados) alrededor del colibrí: 0 = delante, +90 = su costado derecho, ±180 = detrás.
//
// ES-0035: los mundos son los reales (±10 unidades, con silueta y orientación propias). Cada uno
// tiene tres momentos atados al scroll: lejano (aproximación), medio (la parada, con el texto) y
// dentro (el colibrí lo atraviesa camino del siguiente). Aquí se decide también cuándo se ve cada
// mundo, qué «progreso» recibe y cuándo crece y se retira cada filamento.
import * as THREE from 'three';

/** Avances de las seis anclas (los seis momentos con texto). */
export const ANCLAS = [0, 0.2, 0.4, 0.6, 0.8, 1];
/** El colibrí está en reposo antes de DESPEGUE y después de POSADA; entre medias, vuela. */
export const DESPEGUE = 0.13;
export const POSADA = 0.965;
const SALIDA = 0.14; // el recorrido empieza un instante después de despegar
/** A partir de aquí vuelven a verse los tres mundos (plano de cierre). */
const CIERRE_DESDE = 0.875;
/** Un mundo se monta con esta antelación de avance respecto a su primera aparición. */
const ANTELACION = 0.12;
/**
 * Distancia del colibrí al centro de un mundo ya atravesado a partir de la cual ese mundo queda
 * entero a la espalda de la cámara (envolvente 12,5 + los ≈ 5 que la cámara va por detrás).
 */
const RADIO_FUERA = 21;

// Claves de la cámara: avance de cada columna de las tablas. 0,4 / 0,6 / 0,8 son las paradas;
// 0,5 / 0,7 caen dentro del mundo recién visitado (en el último, «dentro» llega antes: ≈ 0,86).
const CLAVES = [0, 0.08, 0.14, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1];

/**
 * Composición por formato. No es un mismo plano recortado.
 * · escritorio: los mundos van en arco alrededor del punto final; el cierre los ve repartidos en
 *   horizontal desde el centro del arco.
 * · movil: van en línea y descendiendo; el cierre los ve apilados en profundidad y en vertical.
 * Por mundo: pos (centro), parada (distancia del colibrí al centro en su parada), paso (por dónde
 * lo atraviesa, relativo al centro), alabeo (giro del mundo alrededor del eje de mirada, radianes).
 * theta: la cámara rodea al colibrí hasta quedar a su espalda (≈ −198) y ahí se queda; al final es
 * él quien se vuelve. cx, cy: dónde cae el punto de mira (−1…1).
 * giro_parada: grados que el colibrí se vuelve en cada parada para ofrecer el perfil a la cámara.
 */
export const COMPOSICION = {
  escritorio: {
    // En «V» vista desde el punto final: Gastro y Operis cerca y a los lados, Travel al fondo y en el
    // centro. Entre dos mundos hay al menos 58 unidades: la parada de uno queda fuera del anterior.
    mundos: {
      gastro: { pos: [118, 10, 45], parada: 38, paso: [0, 2.2, 2.5], alabeo: 0 },
      travel: { pos: [150, 24, -20], parada: 36, paso: [0, 0, 0], alabeo: 0 },
      operis: { pos: [182, 12, 45], parada: 36, paso: [0, 0.8, 0], alabeo: 0 },
    },
    primer_mundo_desde: 0.16,
    giro_parada: 58,
    // Final: el colibrí vuelve hacia el visitante y se vuelve; los tres mundos quedan a su espalda.
    // Final: el colibrí vuelve hacia el visitante y gira sobre sí mismo hasta ofrecer tres cuartos de
    // frente («giro»: ángulo entre su pico y la cámara); los tres mundos quedan a su espalda.
    final: { pos: [150, 16, 135], dir: [-0.3, 0.15, 1], foco: [150, 16, 10], giro: 40 },
    theta: [58, 0, -90, -150, -185, -198, -198, -198, -198, -198, -186, -174],
    dist: [5.6, 4.0, 4.4, 5.2, 5.8, 6.4, 4.8, 6.4, 4.8, 6.4, 5.6, 5.6],
    elev: [3, -3, 2, 9, 10, 8, 6, 8, 6, 8, 10, 12],
    mira: [0, 0, 0, 0.05, 0.35, 0.8, 0.25, 0.8, 0.25, 0.8, 0.7, 0.9],
    alinea: [0, 0, 0, 0, 0.5, 1, 0.3, 1, 0.3, 1, 1, 1],
    campo: [27, 27, 27, 29, 31, 33, 40, 33, 40, 33, 36, 37],
    cx: [0.34, 0.12, 0, -0.2, -0.08, -0.12, 0, -0.12, 0, -0.12, 0, 0],
    cy: [0.02, 0, 0, 0.02, 0.04, 0.02, 0.04, 0.02, 0.04, 0.02, 0.3, 0.52],
    niebla: [0.016, 0.016, 0.016, 0.016, 0.014, 0.011, 0.012, 0.011, 0.012, 0.011, 0.008, 0.004],
  },
  movil: {
    // El viaje desciende. Vistos desde el punto final quedan en columna: Gastro lejos y arriba,
    // Travel en medio, Operis cerca y abajo; cada uno más grande que el anterior.
    mundos: {
      gastro: { pos: [100.7, 20.5, 3], parada: 54, paso: [0, 2.2, 2.5], alabeo: 0 },
      travel: { pos: [154.1, -25, -12], parada: 48, paso: [0, 0, 0], alabeo: 0 },
      operis: { pos: [215.1, -56.3, 10], parada: 40, paso: [0, 0.8, 0], alabeo: 0 },
    },
    primer_mundo_desde: 0.22,
    giro_parada: 62,
    // Final: el colibrí sigue de frente y se vuelve; la cámara mira atrás y arriba, hacia el camino recorrido.
    final: { pos: [300, -60, 0], dir: [1, 0, 0], foco: [150, -55, 0], giro: 40 },
    theta: [58, 0, -90, -168, -180, -186, -186, -186, -186, -186, -186, -185],
    dist: [6.6, 5.0, 5.4, 6.2, 6.8, 7.5, 5.5, 7.5, 5.5, 7.5, 6.5, 9],
    elev: [4, -2, 3, 12, 14, 10, 8, 10, 8, 10, 8, 6.5],
    mira: [0, 0, 0, 0.02, 0.3, 0.85, 0.3, 0.85, 0.3, 0.85, 0.7, 0.9],
    alinea: [0, 0, 0, 0, 0.5, 1, 0.3, 1, 0.3, 1, 1, 1],
    campo: [40, 40, 40, 42, 44, 48, 54, 48, 54, 48, 52, 54],
    cx: [0, 0, 0, 0.1, 0, 0, 0, 0, 0, 0, 0, 0],
    cy: [0.3, 0.2, 0.2, 0.2, 0.2, 0.22, 0.15, 0.22, 0.15, 0.22, 0.12, 0.06],
    niebla: [0.012, 0.012, 0.012, 0.012, 0.011, 0.009, 0.01, 0.009, 0.01, 0.009, 0.007, 0.004],
  },
};

const grados = THREE.MathUtils.degToRad;
const fijar = THREE.MathUtils.clamp;
const suave = (a, b, x) => { const t = fijar((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/** Interpolación cúbica monótona (Fritsch–Carlson) con pendiente nula en los extremos. */
function curva(xs, ys) {
  const n = xs.length;
  const h = [];
  const d = [];
  const m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) { h[i] = xs[i + 1] - xs[i]; d[i] = (ys[i + 1] - ys[i]) / h[i]; }
  for (let i = 1; i < n - 1; i++) {
    m[i] = d[i - 1] * d[i] <= 0 ? 0
      : (3 * (h[i - 1] + h[i])) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i]);
  }
  return (x) => {
    const v = fijar(x, xs[0], xs[n - 1]);
    let i = 0;
    while (i < n - 2 && v > xs[i + 1]) i++;
    const t = (v - xs[i]) / h[i];
    const t2 = t * t;
    const t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h[i] * m[i]
      + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h[i] * m[i + 1];
  };
}

const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);

function hermite(P, s, salida) {
  const s2 = s * s;
  const s3 = s2 * s;
  return salida.set(0, 0, 0)
    .addScaledVector(P.p0, 2 * s3 - 3 * s2 + 1).addScaledVector(P.t0, s3 - 2 * s2 + s)
    .addScaledVector(P.p1, -2 * s3 + 3 * s2).addScaledVector(P.t1, s3 - s2);
}
function hermiteDerivada(P, s, salida) {
  const s2 = s * s;
  return salida.set(0, 0, 0)
    .addScaledVector(P.p0, 6 * s2 - 6 * s).addScaledVector(P.t0, 3 * s2 - 4 * s + 1)
    .addScaledVector(P.p1, -6 * s2 + 6 * s).addScaledVector(P.t1, 3 * s2 - 2 * s);
}
/** Pieza de camino entre dos puntos; k0 y k1 escalan las tangentes (0,5 = llega frenando; 1 = pasa de largo). */
function pieza(p0, d0, k0, p1, d1, k1) {
  const L = p0.distanceTo(p1);
  return { p0, p1, t0: d0.clone().multiplyScalar(L * k0), t1: d1.clone().multiplyScalar(L * k1), L };
}

const mezclarAngulo = (a, b, t) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;

/**
 * Construye el camino de un formato («escritorio» o «movil»).
 * `ajustes` es la lista «mundos» de escena.json: de ahí salen los valores de progreso «medio» y «cierre».
 */
export function crearCamino(formato, ajustes = []) {
  const C = COMPOSICION[formato];
  const orden = Object.keys(C.mundos);
  const mundos = Object.fromEntries(orden.map((id) => [id, V(C.mundos[id].pos)]));
  const origen = new THREE.Vector3(0, 0, 0);

  // Paradas: frente a cada mundo, a «parada» unidades de su centro, llegando con el pico hacia él.
  // Después lo atraviesa por «paso» sin frenar y sigue hacia la parada siguiente.
  const paradas = [];
  const dentro = [];
  const dirs = [];
  let previo = origen;
  for (const id of orden) {
    const dir = mundos[id].clone().sub(previo).normalize();
    paradas.push(mundos[id].clone().addScaledVector(dir, -C.mundos[id].parada));
    dentro.push(mundos[id].clone().add(V(C.mundos[id].paso ?? [0, 0, 0])));
    dirs.push(dir);
    previo = mundos[id];
  }
  const posFinal = V(C.final.pos);
  const dirFinal = V(C.final.dir).normalize();
  const tramos = [{ pa: SALIDA, pb: ANCLAS[2], piezas: [pieza(origen, new THREE.Vector3(1, 0, 0), 0.5, paradas[0], dirs[0], 0.5)] }];
  orden.forEach((id, i) => {
    const fin = i < orden.length - 1 ? { pos: paradas[i + 1], dir: dirs[i + 1] } : { pos: posFinal, dir: dirFinal };
    tramos.push({
      pa: ANCLAS[i + 2],
      pb: ANCLAS[i + 3],
      piezas: [pieza(paradas[i], dirs[i], 0.5, dentro[i], dirs[i], 1), pieza(dentro[i], dirs[i], 1, fin.pos, fin.dir, 0.5)],
    });
  });
  for (const T of tramos) {
    const total = T.piezas.reduce((s, P) => s + P.L, 0);
    let acumulado = 0;
    for (const P of T.piezas) { P.f0 = acumulado / total; acumulado += P.L; P.f1 = acumulado / total; }
  }

  const foco = V(C.final.foco);
  const thetaFinal = grados(C.theta.at(-1));
  // Al final la cámara queda a la espalda de la línea colibrí → mundos (θ final, con «alinea» = 1) y
  // es el colibrí quien gira sobre sí mismo hasta mirar casi hacia ella: se le ve de tres cuartos.
  const haciaFoco = Math.atan2(foco.z - C.final.pos[2], foco.x - C.final.pos[0]);
  const rumboFinal = haciaFoco + thetaFinal - grados(C.final.giro);

  const tabla = Object.fromEntries(['theta', 'dist', 'elev', 'mira', 'alinea', 'campo', 'cx', 'cy', 'niebla']
    .map((k) => [k, curva(CLAVES, C[k])]));

  const tanCompartida = new THREE.Vector3();
  const tmp = new THREE.Vector3();
  const tanTmp = new THREE.Vector3();

  /** Posición y tangente del colibrí en p. */
  function ave(p, pos = new THREE.Vector3(), tan = tanCompartida) {
    if (p <= SALIDA) { tan.set(1, 0, 0); return { pos: pos.set(0, 0, 0), tan, vivo: 0 }; }
    const T = tramos.find((t) => p <= t.pb) ?? tramos.at(-1);
    const u = fijar((p - T.pa) / (T.pb - T.pa), 0, 1);
    const s = u * u * (3 - 2 * u);
    const P = T.piezas.find((x) => s <= x.f1) ?? T.piezas.at(-1);
    const local = fijar((s - P.f0) / (P.f1 - P.f0), 0, 1);
    hermite(P, local, pos);
    hermiteDerivada(P, local, tan).normalize();
    return { pos, tan, vivo: Math.min(1, 4 * u * (1 - u)) };
  }

  /** En cada parada el colibrí se vuelve un poco hacia la cámara: se le ve el perfil, no la espalda. */
  const paradaEn = (p, i) => suave(ANCLAS[i + 2] - 0.08, ANCLAS[i + 2] - 0.015, p) * (1 - suave(ANCLAS[i + 2] + 0.01, ANCLAS[i + 2] + 0.06, p));
  function rumbo(p) {
    const r = ave(p, tmp, tanTmp);
    let psi = Math.atan2(r.tan.z, r.tan.x);
    for (let i = 0; i < orden.length; i++) psi += grados(C.giro_parada) * paradaEn(p, i);
    return mezclarAngulo(psi, rumboFinal, suave(0.9, 1, p));
  }

  // ── Momentos de cada mundo a lo largo del avance (se buscan recorriendo el camino) ──
  const momentos = {};
  orden.forEach((id, i) => {
    const a = ANCLAS[i + 2];
    const b = ANCLAS[i + 3];
    let pDentro = a;
    let menor = Infinity;
    let pFuera = null;
    for (let p = a; p <= b + 1e-9; p += 0.001) {
      const { pos } = ave(p, tmp, tanTmp);
      const d = pos.distanceTo(dentro[i]);
      if (d < menor) { menor = d; pDentro = p; }
    }
    for (let p = pDentro; p <= 1; p += 0.001) {
      if (ave(p, tmp, tanTmp).pos.distanceTo(mundos[id]) > RADIO_FUERA) { pFuera = p; break; }
    }
    const desde = i === 0 ? C.primer_mundo_desde : ANCLAS[i + 1] + 0.06;
    const A = ajustes.find((x) => x.id === id)?.progreso ?? {};
    const medio = A.medio ?? 0.55;
    const cierre = A.cierre ?? 0.4;
    // Progreso de llegada, atado al scroll: 0 lejos → «medio» en la parada → 1 dentro → «cierre» al final.
    const xs = [desde, a - 0.09, a, pDentro];
    const ys = [0, medio * 0.7, medio, 1];
    const pSalida = pFuera ?? Math.min(0.995, pDentro + 0.05);
    xs.push(pSalida);
    ys.push(Math.max(medio, cierre));
    if (pSalida < 0.94) { xs.push(Math.max(pSalida + 0.02, 0.94)); ys.push(cierre); }
    xs.push(1.0001);
    ys.push(cierre);
    momentos[id] = {
      desde,
      montar_desde: Math.max(0, desde - ANTELACION),
      parada: a,
      dentro: Math.round(pDentro * 1000) / 1000,
      fuera: pFuera === null ? null : Math.round(pFuera * 1000) / 1000,
      progreso: curva(xs, ys),
    };
  });

  const focoMovil = new THREE.Vector3();
  /** Punto del universo al que tiende la mirada: el mundo del tramo y, al final, el conjunto. */
  function puntoDeInteres(p) {
    const [g, t, o] = orden.map((id) => mundos[id]);
    if (p <= 0.52) return focoMovil.lerpVectors(g, t, suave(0.43, 0.52, p));
    if (p <= 0.72) return focoMovil.lerpVectors(t, o, suave(0.63, 0.72, p));
    return focoMovil.lerpVectors(o, foco, suave(0.81, 0.9, p));
  }

  const E = {
    ave: new THREE.Vector3(), rumbo: 0, cabeceo: 0, alabeo: 0,
    camara: new THREE.Vector3(), mira: new THREE.Vector3(), campo: 30, cx: 0, cy: 0,
    niebla: 0.016, mundos: {}, visibles: {}, montar: {},
    relaciones: { paradas: orden.map(() => ({ crece: 0, retira: 0 })), cierre: orden.map(() => 0) },
  };
  const frente = new THREE.Vector3();
  const derecha = new THREE.Vector3();
  const tan = new THREE.Vector3();

  /** Todo lo que la escena necesita saber en el avance p. Devuelve siempre el mismo objeto. */
  function evaluar(p) {
    const e = 0.004;
    const giro = Math.atan2(Math.sin(rumbo(p + e) - rumbo(p - e)), Math.cos(rumbo(p + e) - rumbo(p - e))) / (2 * e);
    const psi = rumbo(p);
    const r = ave(p, E.ave, tan);
    E.rumbo = psi;
    E.cabeceo = Math.asin(fijar(tan.y, -1, 1)) * 0.7 * r.vivo;
    E.alabeo = fijar(giro * 0.05, -0.4, 0.4);

    // «alinea»: ante un mundo, la cámara se coloca respecto a la línea colibrí → mundo (no respecto al
    // rumbo), para que el colibrí caiga siempre en el mismo sitio del encuadre gire o no sobre sí mismo.
    const interes = puntoDeInteres(p);
    const al = tabla.alinea(p);
    const dx = interes.x - E.ave.x;
    const dy = interes.y - E.ave.y;
    const dz = interes.z - E.ave.z;
    const psiTan = Math.atan2(tan.z, tan.x);
    const psiCam = mezclarAngulo(mezclarAngulo(psiTan, rumboFinal, suave(0.9, 1, p)), Math.atan2(dz, dx), al);
    const th = grados(tabla.theta(p));
    const el = grados(tabla.elev(p)) - Math.atan2(dy, Math.hypot(dx, dz)) * al;
    const d = tabla.dist(p);
    frente.set(Math.cos(psiCam), 0, Math.sin(psiCam));
    derecha.set(-Math.sin(psiCam), 0, Math.cos(psiCam));
    E.camara.copy(E.ave)
      .addScaledVector(frente, d * Math.cos(el) * Math.cos(th))
      .addScaledVector(derecha, d * Math.cos(el) * Math.sin(th));
    E.camara.y += d * Math.sin(el);
    E.mira.lerpVectors(E.ave, interes, tabla.mira(p));
    E.campo = tabla.campo(p);
    E.cx = tabla.cx(p);
    E.cy = tabla.cy(p);
    E.niebla = tabla.niebla(p);

    // Mundos: solo se ve el del tramo (aproximación, parada, travesía) y, en el cierre, los tres.
    orden.forEach((id, i) => {
      const M = momentos[id];
      const enTramo = p >= M.desde && (M.fuera === null || p <= M.fuera);
      E.visibles[id] = enTramo || p >= CIERRE_DESDE;
      E.montar[id] = p >= M.montar_desde;
      E.mundos[id] = M.progreso(p);
      // Filamento de la parada: crece cuando el colibrí llega y se retira cuando entra en el mundo.
      const a = M.parada;
      E.relaciones.paradas[i].crece = suave(a - 0.075, a - 0.008, p);
      E.relaciones.paradas[i].retira = suave(a + 0.02, a + 0.07, p);
      // Cierre: los tres filamentos nacen uno tras otro desde el colibrí ya quieto.
      E.relaciones.cierre[i] = suave(0.9 + 0.02 * i, 0.965 + 0.015 * i, p);
    });
    return E;
  }

  // Hacia dónde debe mirar cada mundo: a la cámara de su parada.
  const haciaCamara = {};
  orden.forEach((id, i) => {
    evaluar(ANCLAS[i + 2]);
    haciaCamara[id] = E.camara.clone().sub(mundos[id]).normalize();
  });

  return {
    formato, mundos, orden, ave, evaluar,
    paradas: paradas.map((v) => v.clone()),
    final: posFinal.clone(),
    momentos,
    haciaCamara,
    alabeo: Object.fromEntries(orden.map((id) => [id, C.mundos[id].alabeo ?? 0])),
  };
}
